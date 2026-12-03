"""
Общая логика чек-листа подготовки к поездке TravelMind.

Используется:
- на странице детального маршрута;
- в PDF-паспорте;
- на карточках «Мои путешествия».
"""

import hashlib
from typing import Any

def checklist_item_key(
    trip_id: int,
    section: str,
    item_text: str,
) -> str:
    """
    Создаёт стабильный ключ конкретного пункта чек-листа.

    Формат совпадает с ключами, уже сохранёнными в БД.
    """
    raw_value = (
        f"{trip_id}|{section}|{item_text}"
    ).encode("utf-8")

    item_hash = hashlib.sha1(raw_value).hexdigest()[:12]

    return f"checklist_{trip_id}_{item_hash}"

def get_preparation_checklist(
    data: dict[str, Any],
) -> list[tuple[str, list[str]]]:
    """
    Формирует чек-лист подготовки без нового запроса к AI.

    Используются сохранённые данные маршрута: активности,
    проживание и список вещей. Приложение не утверждает факт
    бронирований — только предлагает проверить информацию.
    """
    days = data.get("days") or []
    hotels = data.get("hotels") or []
    accommodation = data.get("accommodation") or {}
    packing = data.get("packing") or []

    activities = []

    for day in days:
        if isinstance(day, dict):
            activities.extend(day.get("activities") or [])

    has_paid_activities = any(
        float(activity.get("cost") or 0) > 0
        for activity in activities
        if isinstance(activity, dict)
    )

    has_transport = any(
        str(activity.get("type") or "").upper() == "T"
        for activity in activities
        if isinstance(activity, dict)
    )

    has_accommodation = bool(hotels or accommodation)

    before_trip = [
        "Проверить даты поездки и общий бюджет",
        "Сохранить маршрут TravelMind на телефон",
        "Скачать офлайн-карту района поездки",
    ]

    if has_accommodation:
        before_trip.append(
            "Сравнить варианты проживания и уточнить условия бронирования"
        )

    if has_paid_activities:
        before_trip.append(
            "Проверить необходимость предварительных билетов "
            "для платных мест"
        )

    if has_transport:
        before_trip.append(
            "Проверить время отправления и способ добраться "
            "до первой точки маршрута"
        )

    shortly_before = [
        "Проверить актуальный прогноз погоды",
        "Уточнить режим работы ключевых мест",
        "Сохранить адрес проживания и контакты офлайн",
        "Проверить баланс карты, наличные и способы оплаты",
    ]

    departure_day = [
        "Проверить документы, билеты и подтверждения бронирований",
        "Зарядить телефон и пауэрбанк",
        "Проверить маршрут до точки отправления",
        "Взять банковскую карту и небольшой запас наличных",
    ]

    checklist_sections = [
        ("До поездки", before_trip),
        ("За 1–3 дня до поездки", shortly_before),
        ("В день выезда", departure_day),
    ]

    packing_items = [
        str(item).strip()
        for item in packing
        if str(item).strip()
    ]

    if packing_items:
        checklist_sections.append(
            ("Что взять с собой", packing_items)
        )

    return checklist_sections
def get_preparation_progress(
    trip_id: int,
    data: dict[str, Any],
    checklist_statuses: dict[str, bool],
) -> tuple[int, int, int]:
    """
    Считает прогресс подготовки конкретной поездки.

    Возвращает:
    - количество выполненных пунктов;
    - общее количество пунктов;
    - процент выполнения от 0 до 100.

    В расчёт попадают только пункты, которые пользователь реально
    видит в разделе подготовки данного маршрута.
    """
    checklist_sections = get_preparation_checklist(data)

    total_items = 0
    completed_items = 0

    for section_title, section_items in checklist_sections:
        for item_text in section_items:
            total_items += 1

            item_key = checklist_item_key(
                trip_id=trip_id,
                section=section_title,
                item_text=item_text,
            )

            if checklist_statuses.get(item_key, False):
                completed_items += 1

    progress_percent = (
        round((completed_items / total_items) * 100)
        if total_items
        else 0
    )

    return completed_items, total_items, progress_percent
