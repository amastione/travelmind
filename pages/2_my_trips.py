"""Страница истории поездок: список, открытие и удаление."""

import json
from datetime import date, datetime
from html import escape

import streamlit as st

import auth
import branding
import cover_selector
import db
import site_access
from preparation_checklist import get_preparation_progress


st.set_page_config(
    page_title="Мои путешествия",
    page_icon="🧳",
    layout="wide",
)

site_access.require_site_access()

# Без авторизации не пускаем на страницу.
user_id = auth.require_auth()


CSS = """
<style>
.stApp {
    background:
        radial-gradient(
            circle at 10% 8%,
            rgba(34, 211, 238, 0.13),
            transparent 28%
        ),
        radial-gradient(
            circle at 90% 90%,
            rgba(139, 92, 246, 0.17),
            transparent 35%
        ),
        linear-gradient(
            135deg,
            #070B14 0%,
            #0D1628 50%,
            #101426 100%
        );
    color: #F4F7FB;
}

.block-container {
    max-width: 1200px;
    padding-top: 2.5rem;
    padding-bottom: 4rem;
}

#MainMenu,
footer {
    visibility: hidden;
}

h1,
h2,
h3 {
    color: #F8FAFC !important;
}

.tm-page-eyebrow {
    color: #67E8F9;
    font-size: 0.82rem;
    font-weight: 750;
    letter-spacing: 0.09rem;
    text-transform: uppercase;
}

.tm-page-title {
    margin: 0.35rem 0 0 !important;
    color: #F8FAFC !important;
    font-size: 2.45rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.06rem;
}

.tm-page-description {
    margin: 0.7rem 0 1.7rem;
    color: #AAB8CE;
    font-size: 1.05rem;
}

.tm-counter {
    display: inline-block;
    margin-bottom: 1rem;
    padding: 0.45rem 0.85rem;
    border: 1px solid rgba(34, 211, 238, 0.22);
    border-radius: 999px;
    background: rgba(34, 211, 238, 0.07);
    color: #BCEFF8;
    font-size: 0.88rem;
    font-weight: 600;
}

/* ==========================================================
   ШАПКА КАРТОЧКИ С ФОТО-ОБЛОЖКОЙ
   ========================================================== */

.tm-trip-cover {
    position: relative;
    overflow: hidden;
    min-height: 190px;
    padding: 1.45rem;
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 20px 20px 0 0;
    background-color: #10213C;
    background-repeat: no-repeat;
    background-size: cover;
    background-position: center;
    color: #FFFFFF;
    box-shadow:
        inset 0 -45px 60px rgba(3, 8, 22, 0.45),
        inset 0 1px 0 rgba(255, 255, 255, 0.10);
}

.tm-trip-cover::after {
    position: absolute;
    inset: 0;
    z-index: 0;
    background:
        linear-gradient(
            90deg,
            rgba(4, 10, 25, 0.91) 0%,
            rgba(6, 15, 34, 0.74) 43%,
            rgba(8, 15, 34, 0.28) 100%
        );
    content: "";
}

.tm-trip-cover-content {
    position: relative;
    z-index: 1;
    max-width: 78%;
}

.tm-trip-cover-icon {
    margin-bottom: 0.55rem;
    font-size: 2rem;
    filter: drop-shadow(0 3px 8px rgba(0, 0, 0, 0.35));
}

.tm-trip-cover-title {
    color: #FFFFFF;
    font-size: 1.55rem;
    font-weight: 800;
    letter-spacing: -0.03rem;
    line-height: 1.2;
    text-shadow: 0 2px 14px rgba(0, 0, 0, 0.40);
}

.tm-trip-cover-place {
    margin-top: 0.42rem;
    color: rgba(245, 250, 255, 0.88);
    font-size: 0.95rem;
    text-shadow: 0 2px 12px rgba(0, 0, 0, 0.38);
}

.tm-trip-body {
    min-height: 142px;
    padding: 1.25rem 1.35rem 1.35rem;
    border-right: 1px solid rgba(148, 163, 184, 0.18);
    border-bottom: 1px solid rgba(148, 163, 184, 0.18);
    border-left: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 0 0 20px 20px;
    background: rgba(15, 23, 42, 0.73);
}

.tm-trip-meta {
    color: #AAB8CE;
    font-size: 0.92rem;
    line-height: 1.65;
}

.tm-trip-budget {
    margin-top: 0.75rem;
    color: #EAF4FF;
    font-size: 1.08rem;
    font-weight: 700;
}

.tm-trip-budget span {
    color: #67E8F9;
}

/* ==========================================================
   СТАТУС И ДЛИТЕЛЬНОСТЬ ПОЕЗДКИ
   ========================================================== */

.tm-trip-status-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.55rem;
    align-items: center;
    margin-bottom: 0.85rem;
}

.tm-trip-status {
    display: inline-flex;
    align-items: center;
    padding: 0.34rem 0.68rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 750;
}

.tm-trip-status.upcoming {
    border: 1px solid rgba(103, 232, 249, 0.34);
    background: rgba(34, 211, 238, 0.10);
    color: #A5F3FC;
}

.tm-trip-status.active {
    border: 1px solid rgba(74, 222, 128, 0.38);
    background: rgba(74, 222, 128, 0.12);
    color: #BBF7D0;
}

.tm-trip-status.completed {
    border: 1px solid rgba(167, 139, 250, 0.34);
    background: rgba(139, 92, 246, 0.12);
    color: #DDD6FE;
}

.tm-trip-status.unknown {
    border: 1px solid rgba(148, 163, 184, 0.30);
    background: rgba(148, 163, 184, 0.10);
    color: #CBD5E1;
}

.tm-trip-duration {
    color: #AAB8CE;
    font-size: 0.84rem;
    font-weight: 650;
}
/* ==========================================================
   ПРОГРЕСС ПОДГОТОВКИ
   ========================================================== */

.tm-preparation {
    margin-top: 1rem;
    padding-top: 0.95rem;
    border-top: 1px solid rgba(148, 163, 184, 0.14);
}

.tm-preparation-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    margin-bottom: 0.5rem;
    color: #C9D7EA;
    font-size: 0.86rem;
    font-weight: 650;
}

.tm-preparation-percent {
    color: #67E8F9;
    font-weight: 800;
}

.tm-preparation-track {
    overflow: hidden;
    height: 7px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.16);
}

.tm-preparation-fill {
    height: 100%;
    border-radius: inherit;
    background: linear-gradient(
        90deg,
        #06B6D4,
        #22D3EE,
        #8B5CF6
    );
    box-shadow: 0 0 12px rgba(34, 211, 238, 0.34);
}
.tm-empty {
    margin-top: 1rem;
    padding: 2.6rem 1.5rem;
    border: 1px solid rgba(34, 211, 238, 0.20);
    border-radius: 22px;
    background: rgba(15, 23, 42, 0.64);
    text-align: center;
}

.tm-empty-icon {
    font-size: 3rem;
}

.tm-empty-title {
    margin-top: 0.8rem;
    color: #F8FAFC;
    font-size: 1.4rem;
    font-weight: 750;
}

.tm-empty-text {
    margin-top: 0.45rem;
    color: #AAB8CE;
}

.stButton > button,
.stLinkButton > a {
    width: 100%;
    min-height: 44px;
    border: 0 !important;
    border-radius: 12px !important;
    background: linear-gradient(
        135deg,
        #06B6D4 0%,
        #22D3EE 48%,
        #8B5CF6 100%
    ) !important;
    color: #FFFFFF !important;
    font-size: 0.95rem;
    font-weight: 700;
    box-shadow: 0 10px 22px rgba(34, 211, 238, 0.16);
    transition:
        transform 180ms ease,
        filter 180ms ease,
        box-shadow 180ms ease;
}

.stButton > button:hover,
.stLinkButton > a:hover {
    transform: translateY(-2px);
    filter: brightness(1.08);
    box-shadow: 0 15px 28px rgba(34, 211, 238, 0.25);
}

[data-testid="stAlert"] {
    border-radius: 14px;
}

/* Яркие кнопки навигации Streamlit */

section[data-testid="stMain"] a[data-testid="stPageLink-NavLink"],
[data-testid="stPageLink-NavLink"] {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    min-height: 48px !important;
    padding: 0.7rem 1rem !important;
    border: 1px solid rgba(234, 252, 255, 0.60) !important;
    border-radius: 14px !important;
    background:
        linear-gradient(
            135deg,
            #069FBE 0%,
            #1DCDE6 46%,
            #568DF0 72%,
            #8057E9 100%
        ) !important;
    color: #FFFFFF !important;
    text-decoration: none !important;
    font-size: 0.96rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.01rem !important;
    box-shadow:
        0 10px 22px rgba(34, 211, 238, 0.22),
        0 7px 18px rgba(139, 92, 246, 0.16),
        inset 0 1px 0 rgba(255, 255, 255, 0.28) !important;
    transition:
        transform 180ms ease,
        filter 180ms ease,
        box-shadow 180ms ease !important;
}

section[data-testid="stMain"] a[data-testid="stPageLink-NavLink"] p,
[data-testid="stPageLink-NavLink"] p {
    margin: 0 !important;
    color: #FFFFFF !important;
    font-size: 0.96rem !important;
    font-weight: 800 !important;
}

section[data-testid="stMain"] a[data-testid="stPageLink-NavLink"]:hover,
[data-testid="stPageLink-NavLink"]:hover {
    transform: translateY(-2px) !important;
    filter: brightness(1.09) saturate(1.06) !important;
    box-shadow:
        0 16px 30px rgba(34, 211, 238, 0.29),
        0 12px 25px rgba(139, 92, 246, 0.21),
        inset 0 1px 0 rgba(255, 255, 255, 0.34) !important;
}

section[data-testid="stMain"] a[data-testid="stPageLink-NavLink"]:focus-visible,
[data-testid="stPageLink-NavLink"]:focus-visible {
    outline: 3px solid rgba(125, 235, 250, 0.88) !important;
    outline-offset: 3px !important;
}

@media (max-width: 640px) {
    .block-container {
        padding: 1.8rem 1rem 3rem;
    }

    .tm-page-title {
        font-size: 2rem !important;
    }

    .tm-trip-cover {
        min-height: 175px;
        padding: 1.2rem;
    }

    .tm-trip-cover-content {
        max-width: 100%;
    }

    .tm-trip-cover-title {
        font-size: 1.3rem;
    }
}
</style>
"""


st.markdown(CSS, unsafe_allow_html=True)

# Вызывается после локального CSS, чтобы заменить старые яркие
# градиенты на стеклянный дизайн кнопок.
branding.apply_clean_layout()
branding.apply_glass_buttons()
branding.show_author_mark()

auth.render_main_menu_button()


# ==========================================================
# ТЕМЫ КАРТОЧЕК ПОЕЗДОК
# ==========================================================

THEMES = {
    "city": {
        "icon": "🏙️",
        "label": "Городское путешествие",
        "background": (
            "linear-gradient(135deg, #0B1D3A 0%, #145DA0 52%, #6D28D9 100%)"
        ),
    },
    "mountains": {
        "icon": "🏔️",
        "label": "Горное путешествие",
        "background": (
            "linear-gradient(135deg, #102A43 0%, #1F6F78 48%, #5C3D99 100%)"
        ),
    },
    "beach": {
        "icon": "🏖️",
        "label": "Отдых у моря",
        "background": (
            "linear-gradient(135deg, #075985 0%, #0891B2 45%, #F59E0B 100%)"
        ),
    },
    "culture": {
        "icon": "🏛️",
        "label": "Культурный маршрут",
        "background": (
            "linear-gradient(135deg, #3F1D2E 0%, #8B4513 50%, #D97706 100%)"
        ),
    },
    "food": {
        "icon": "🍜",
        "label": "Гастрономическое путешествие",
        "background": (
            "linear-gradient(135deg, #4C1D1D 0%, #B45309 48%, #EAB308 100%)"
        ),
    },
    "nature": {
        "icon": "🌲",
        "label": "Путешествие на природу",
        "background": (
            "linear-gradient(135deg, #052E16 0%, #15803D 48%, #0F766E 100%)"
        ),
    },
    "adventure": {
        "icon": "🧭",
        "label": "Активное приключение",
        "background": (
            "linear-gradient(135deg, #3B0764 0%, #7E22CE 48%, #DB2777 100%)"
        ),
    },
    "mixed": {
        "icon": "✈️",
        "label": "Новое путешествие",
        "background": (
            "linear-gradient(135deg, #0F172A 0%, #0E7490 50%, #6D28D9 100%)"
        ),
    },
}


def trip_value(trip, key, default=None):
    """Безопасно получает значение из sqlite3.Row или dict."""
    try:
        value = trip[key]
    except (KeyError, IndexError, TypeError):
        return default

    return default if value is None else value


def format_date_ru(value) -> str:
    """Преобразует дату YYYY-MM-DD в DD/MM/YYYY для интерфейса."""
    if not value:
        return ""

    text = str(value)

    try:
        return datetime.strptime(
            text[:10],
            "%Y-%m-%d",
        ).strftime("%d/%m/%Y")
    except ValueError:
        return text

def parse_trip_date(value):
    """Преобразует дату маршрута в date или возвращает None."""
    if not value:
        return None

    try:
        return datetime.strptime(
            str(value)[:10],
            "%Y-%m-%d",
        ).date()
    except ValueError:
        return None


def get_trip_status(
    start_date_value,
    end_date_value,
) -> tuple[str, str]:
    """
    Возвращает название статуса и CSS-класс карточки поездки.
    """
    start = parse_trip_date(start_date_value)
    end = parse_trip_date(end_date_value)

    if not start or not end:
        return "Даты не указаны", "unknown"

    today = date.today()

    if today < start:
        return "Скоро", "upcoming"

    if start <= today <= end:
        return "Сейчас в поездке", "active"

    return "Завершена", "completed"

def get_trip_data(trip) -> dict:
    """Безопасно читает JSON-данные AI-маршрута из поля data."""
    raw_data = trip_value(trip, "data", "")

    if not raw_data:
        return {}

    try:
        parsed_data = json.loads(raw_data)
        return parsed_data if isinstance(parsed_data, dict) else {}
    except (json.JSONDecodeError, TypeError):
        return {}


def get_trip_theme(trip):
    """Определяет тему карточки по AI cover_theme или тексту поездки."""
    trip_data = get_trip_data(trip)
    theme_key = str(trip_data.get("cover_theme", "")).lower()

    if theme_key in THEMES:
        return THEMES[theme_key]

    title = str(trip_value(trip, "title", ""))
    destination = str(trip_value(trip, "destination", ""))
    text = f"{title} {destination}".lower()

    if any(
        word in text
        for word in [
            "горы",
            "эльбрус",
            "алтай",
            "кавказ",
            "домбай",
            "архыз",
            "швейцари",
        ]
    ):
        return THEMES["mountains"]

    if any(
        word in text
        for word in [
            "море",
            "пляж",
            "сочи",
            "бали",
            "турция",
            "анталья",
            "тайланд",
            "таиланд",
            "пхукет",
            "египет",
        ]
    ):
        return THEMES["beach"]

    if any(
        word in text
        for word in [
            "еда",
            "кухня",
            "ресторан",
            "гастро",
            "вино",
            "винный",
        ]
    ):
        return THEMES["food"]

    if any(
        word in text
        for word in [
            "лес",
            "озеро",
            "парк",
            "природ",
            "байкал",
            "карел",
        ]
    ):
        return THEMES["nature"]

    if any(
        word in text
        for word in [
            "музей",
            "истор",
            "культур",
            "архитект",
            "петербург",
            "рим",
            "афины",
        ]
    ):
        return THEMES["culture"]

    if any(
        word in text
        for word in [
            "актив",
            "поход",
            "серф",
            "дайвинг",
            "приключ",
        ]
    ):
        return THEMES["adventure"]

    return THEMES["city"]


def get_trip_travel_type(trip) -> str:
    """
    Получает тип путешествия из JSON AI-данных.

    Функция поддерживает несколько вероятных названий полей,
    чтобы не ломать старые маршруты.
    """
    trip_data = get_trip_data(trip)

    for key in (
        "travel_type",
        "trip_type",
        "type",
        "category",
    ):
        value = trip_data.get(key)

        if value:
            return str(value)

    return ""
def get_trip_cover_profile(trip) -> str:
    """
    Получает AI-профиль обложки из JSON-данных маршрута.

    Новые маршруты содержат, например:
    "cover_profile": "moscow"

    У старых поездок этого поля может не быть — тогда вернётся
    пустая строка, и cover_selector применит fallback-логику.
    """
    trip_data = get_trip_data(trip)

    return str(
        trip_data.get("cover_profile", "")
    ).strip().lower()

def build_cover_style(
    cover_url: str | None,
    fallback_background: str,
) -> str:
    """
    Формирует inline-CSS для обложки.

    Если картинка не найдена, используется старый градиентный фон.
    """
    if not cover_url:
        return f"background: {fallback_background};"

    safe_cover_url = escape(cover_url, quote=True)

    return f"""
        background-color: #0B1D3A;
        background-image:
            linear-gradient(
                90deg,
                rgba(4, 10, 25, 0.91) 0%,
                rgba(6, 15, 34, 0.74) 43%,
                rgba(8, 15, 34, 0.28) 100%
            ),
            url('{safe_cover_url}');
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
    """


# ==========================================================
# ШАПКА СТРАНИЦЫ
# ==========================================================

st.markdown(
    '<div class="tm-page-eyebrow">TravelMind AI</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<h1 class="tm-page-title">🧳 Мои путешествия</h1>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="tm-page-description">
        Здесь хранятся созданные AI-маршруты, бюджеты и планы ваших будущих поездок.
    </div>
    """,
    unsafe_allow_html=True,
)


# ==========================================================
# ПОЛУЧЕНИЕ ПОЕЗДОК
# ==========================================================

trips = db.list_trips(user_id)

if not trips:
    st.markdown(
        """
        <div class="tm-empty">
            <div class="tm-empty-icon">✈️</div>
            <div class="tm-empty-title">Путешествий пока нет</div>
            <div class="tm-empty-text">
                Создайте первую поездку — TravelMind подготовит маршрут за несколько минут.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    st.page_link(
        "pages/1_new_trip.py",
        label="✨ Спланировать первую поездку",
        use_container_width=True,
    )

    st.stop()

st.markdown(
    f'<div class="tm-counter">Сохранённых путешествий: {len(trips)}</div>',
    unsafe_allow_html=True,
)


# ==========================================================
# СПИСОК ПОЕЗДОК
# ==========================================================

for trip in trips:
    theme = get_trip_theme(trip)

    trip_id = trip_value(trip, "id")
    title_raw = str(trip_value(trip, "title", "Поездка"))
    destination_raw = str(trip_value(trip, "destination", ""))

    start_date_raw = trip_value(trip, "start_date", "")
    end_date_raw = trip_value(trip, "end_date", "")

    trip_status, trip_status_class = get_trip_status(
        start_date_raw,
        end_date_raw,
    )

    start_date_object = parse_trip_date(start_date_raw)
    end_date_object = parse_trip_date(end_date_raw)

    if start_date_object and end_date_object:
        trip_days_count = max(
            (end_date_object - start_date_object).days + 1,
            1,
        )
        trip_days_text = (
            f"{trip_days_count} дн."
            if trip_days_count != 1
            else "1 день"
        )
    else:
        trip_days_text = "Длительность не указана"

    travel_type = get_trip_travel_type(trip)

    # Для новых маршрутов профиль возвращает AI:
    # например, moscow / caucasus_winter / saint_peter.
    # Для старых маршрутов будет пустая строка, и модуль применит
    # резервную классификацию по направлению, дате и типу поездки.
    cover_profile = get_trip_cover_profile(trip)
    
    cover_url = cover_selector.get_cover_data_url(
        destination=destination_raw,
        start_date=start_date_raw,
        travel_type=travel_type,
        cover_profile=cover_profile,
    )
    
    cover_style = build_cover_style(
        cover_url=cover_url,
        fallback_background=theme["background"],
    )

    title = escape(title_raw)
    destination = escape(destination_raw)

    start_date = escape(format_date_ru(start_date_raw))
    end_date = escape(format_date_ru(end_date_raw))

    people = trip_value(trip, "people", 1)
    budget = float(trip_value(trip, "budget", 0) or 0)
    currency = escape(str(trip_value(trip, "currency", "")))

    trip_data = get_trip_data(trip)

    try:
        checklist_statuses = db.get_checklist_statuses(
            trip_id=trip_id,
            user_id=user_id,
        )

        completed_items, total_items, progress_percent = (
            get_preparation_progress(
                trip_id=trip_id,
                data=trip_data,
                checklist_statuses=checklist_statuses,
            )
        )
    except (ValueError, TypeError):
        completed_items = 0
        total_items = 0
        progress_percent = 0

    st.markdown(
        f"""
        <div class="tm-trip-cover" style="{cover_style}">
            <div class="tm-trip-cover-content">
                <div class="tm-trip-cover-icon">{theme["icon"]}</div>
                <div class="tm-trip-cover-title">{title}</div>
                <div class="tm-trip-cover-place">
                    {theme["label"]} · {destination}
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.html(
        f"""
        <div class="tm-trip-body">
            <div class="tm-trip-status-row">
                <span class="tm-trip-status {trip_status_class}">
                    {trip_status}
                </span>
                <span class="tm-trip-duration">
                    🗓️ {trip_days_text}
                </span>
            </div>

            <div class="tm-trip-meta">
                📅 {start_date} — {end_date}<br>
                👥 Путешественников: {people}
            </div>

            <div class="tm-trip-budget">
                Бюджет: <span>{budget:.0f} {currency}</span>
            </div>

            <div class="tm-preparation">
                <div class="tm-preparation-header">
                    <span>✅ Подготовка: {completed_items} из {total_items}</span>
                    <span class="tm-preparation-percent">
                        {progress_percent}%
                    </span>
                </div>
                <div class="tm-preparation-track">
                    <div
                        class="tm-preparation-fill"
                        style="width: {progress_percent}%"
                    ></div>
                </div>
            </div>
        </div>
        """
    )

    st.write("")

    action_open, action_delete = st.columns([3, 1])

    with action_open:
        if st.button(
            "🗺️ Открыть маршрут",
            key=f"open_{trip_id}",
            use_container_width=True,
        ):
            auth.remember_trip(trip_id)
            st.switch_page("pages/3_trip_detail.py")

    with action_delete:
        if st.button(
            "🗑️ Удалить",
            key=f"delete_{trip_id}",
            use_container_width=True,
        ):
            db.delete_trip(trip_id, user_id)
            st.toast(f"Поездка «{title_raw}» удалена")
            st.rerun()

    st.write("")
