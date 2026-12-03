"""Фоновое уточнение адресов сохранённого маршрута."""

import json
import logging
import math
import threading
import time
from concurrent.futures import Future, ThreadPoolExecutor

import requests

import db


logger = logging.getLogger(__name__)

DADATA_GEOLOCATE_URL = (
    "https://suggestions.dadata.ru"
    "/suggestions/api/4_1/rs/geolocate/address"
)

# Ограничиваем число одновременно работающих задач.
_executor = ThreadPoolExecutor(
    max_workers=2,
    thread_name_prefix="trip-addresses",
)

_tasks: dict[tuple[int, int], Future] = {}
_tasks_lock = threading.Lock()


def _resolve_addresses(
    trip_id: int,
    user_id: int,
    api_key: str,
) -> int:
    """
    Выполняется в фоне.

    Не использует Streamlit.
    Сохраняет найденные адреса через безопасное объединение.
    """
    trip = db.get_trip(trip_id, user_id)

    if not trip:
        return 0

    data = json.loads(trip["data"])
    results = []

    # Общий лимит работы с API.
    deadline = time.monotonic() + 60

    headers = {
        "Authorization": f"Token {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    # Одинаковые координаты запрашиваем один раз в рамках задачи.
    address_cache = {}
    stop_requests = False

    with requests.Session() as session:
        session.headers.update(headers)

        for day_index, day in enumerate(data.get("days") or []):
            if stop_requests:
                break

            if not isinstance(day, dict):
                continue

            for activity_index, activity in enumerate(
                day.get("activities") or []
            ):
                if time.monotonic() >= deadline:
                    stop_requests = True
                    break

                if not isinstance(activity, dict):
                    continue

                if str(activity.get("address") or "").strip():
                    continue

                try:
                    lat = float(activity.get("lat"))
                    lon = float(activity.get("lon"))
                except (TypeError, ValueError, OverflowError):
                    continue

                if not (
                    math.isfinite(lat)
                    and math.isfinite(lon)
                    and -90 <= lat <= 90
                    and -180 <= lon <= 180
                ):
                    continue

                coordinates = (lat, lon)

                if coordinates not in address_cache:
                    try:
                        response = session.post(
                            DADATA_GEOLOCATE_URL,
                            json={
                                "lat": lat,
                                "lon": lon,
                                "count": 1,
                                "radius_meters": 100,
                            },
                            timeout=(3, 5),
                        )
                        response.raise_for_status()

                        payload = response.json()
                        suggestions = payload.get("suggestions") or []

                        address = ""

                        if suggestions:
                            first = suggestions[0]

                            if isinstance(first, dict):
                                address = str(
                                    first.get("value") or ""
                                ).strip()

                        address_cache[coordinates] = address

                    except (
                        requests.RequestException,
                        ValueError,
                        TypeError,
                        AttributeError,
                    ):
                        # При проблеме с сервисом прекращаем запросы.
                        # Уже найденные адреса всё равно сохранятся.
                        logger.warning(
                            "Уточнение адресов прервано для поездки %s",
                            trip_id,
                        )
                        stop_requests = True
                        break

                address = address_cache[coordinates]

                if address:
                    results.append(
                        {
                            "day_index": day_index,
                            "activity_index": activity_index,
                            "title": activity.get("title") or "",
                            "lat": lat,
                            "lon": lon,
                            "address": address,
                        }
                    )

    if not results:
        return 0

    return db.merge_trip_addresses(
        trip_id=trip_id,
        user_id=user_id,
        address_results=results,
    )


def start_address_lookup(
    trip_id: int,
    user_id: int,
    api_key: str,
) -> bool:
    """
    Запускает задачу и сразу возвращает управление.

    Повторный запуск работающей задачи блокируется.
    Завершённую задачу можно запустить повторно.
    """
    if not api_key:
        return False

    key = (int(user_id), int(trip_id))

    with _tasks_lock:
        existing = _tasks.get(key)

        if existing is not None and not existing.done():
            return False

        # Удаляем завершённые задачи из реестра.
        for old_key, future in list(_tasks.items()):
            if future.done():
                del _tasks[old_key]

        _tasks[key] = _executor.submit(
            _resolve_addresses,
            int(trip_id),
            int(user_id),
            str(api_key),
        )

    return True


def get_address_lookup_status(
    trip_id: int,
    user_id: int,
) -> str:
    """Возвращает idle, running, done или error."""
    key = (int(user_id), int(trip_id))

    with _tasks_lock:
        future = _tasks.get(key)

    if future is None:
        return "idle"

    if not future.done():
        return "running"

    if future.exception() is not None:
        return "error"

    return "done"
