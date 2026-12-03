"""Страница создания поездки: форма параметров → LLM → запись в БД."""
import json
from datetime import date, timedelta

import streamlit as st
from streamlit_searchbox import st_searchbox

import ai
import auth
import db
import site_access
import branding
import dadata


st.set_page_config(
    page_title="Спланировать поездку",
    page_icon="✈️",
    layout="wide",
)
branding.apply_clean_layout()
site_access.require_site_access()
# Защита страницы: без входа сюда не пустим.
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
    max-width: 1180px;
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

.tm-info-card {
    padding: 1rem 1.15rem;
    border: 1px solid rgba(34, 211, 238, 0.20);
    border-radius: 16px;
    background: rgba(34, 211, 238, 0.06);
    color: #C9D7E8;
    line-height: 1.5;
}

.tm-ready-card {
    margin-top: 1.3rem;
    padding: 2rem 1.5rem;
    border: 1px solid rgba(103, 232, 249, 0.40);
    border-radius: 22px;
    background:
        radial-gradient(
            circle at 15% 5%,
            rgba(34, 211, 238, 0.15),
            transparent 40%
        ),
        linear-gradient(
            135deg,
            rgba(12, 46, 66, 0.86),
            rgba(28, 27, 69, 0.82)
        );
    box-shadow:
        0 18px 42px rgba(0, 0, 0, 0.20),
        inset 0 1px 0 rgba(255, 255, 255, 0.08);
    text-align: center;
}

.tm-ready-icon {
    font-size: 3rem;
}

.tm-ready-title {
    margin-top: 0.5rem;
    color: #FFFFFF;
    font-size: 1.55rem;
    font-weight: 800;
}

.tm-ready-text {
    margin-top: 0.55rem;
    color: #C8D7E9;
    font-size: 1rem;
    line-height: 1.6;
}

[data-testid="stForm"] {
    padding: 1.65rem;
    border: 1px solid rgba(148, 163, 184, 0.20);
    border-radius: 22px;
    background: rgba(15, 23, 42, 0.72);
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.25);
}

/* Подписи у полей формы */
[data-testid="stWidgetLabel"] p,
label,
label p {
    color: #F8FAFC !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}

.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
.stDateInput input {
    border: 1px solid rgba(148, 163, 184, 0.30) !important;
    border-radius: 12px !important;
    background: rgba(7, 11, 20, 0.68) !important;
    color: #F8FAFC !important;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input {
    min-height: 46px;
}

.stTextArea textarea {
    min-height: 110px;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #72819A !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus,
.stNumberInput input:focus,
.stDateInput input:focus {
    border-color: #22D3EE !important;
    box-shadow: 0 0 0 3px rgba(34, 211, 238, 0.13) !important;
}

[data-baseweb="select"] > div {
    min-height: 46px;
    border-radius: 12px !important;
    background: rgba(7, 11, 20, 0.68) !important;
    border-color: rgba(148, 163, 184, 0.30) !important;
}

[data-baseweb="select"] * {
    color: #E5EDF8 !important;
}

.stRadio label {
    color: #D6E0EF !important;
}

.stMultiSelect [data-baseweb="tag"] {
    border-radius: 999px !important;
    background: rgba(34, 211, 238, 0.14) !important;
}

.stFormSubmitButton > button,
.stButton > button {
    width: 100%;
    min-height: 52px;
    border: 0 !important;
    border-radius: 13px !important;
    background: linear-gradient(
        135deg,
        #06B6D4 0%,
        #22D3EE 48%,
        #8B5CF6 100%
    ) !important;
    color: #FFFFFF !important;
    font-size: 1rem;
    font-weight: 750;
    box-shadow: 0 10px 25px rgba(34, 211, 238, 0.20);
    transition:
        transform 180ms ease,
        filter 180ms ease,
        box-shadow 180ms ease;
}

.stFormSubmitButton > button:hover,
.stButton > button:hover {
    transform: translateY(-2px);
    filter: brightness(1.08);
    box-shadow: 0 15px 30px rgba(34, 211, 238, 0.26);
}

[data-testid="stAlert"] {
    border-radius: 14px;
}

/* ----------------------------------------------------------
   ЯРКИЕ КНОПКИ НАВИГАЦИИ STREAMLIT
   ---------------------------------------------------------- */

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

    [data-testid="stForm"] {
        padding: 1.15rem;
    }
}
/* Компактные кнопки-подсказки DaData */
/* Скругление внешних углов поля поиска streamlit-searchbox */
/* Белая подпись над поиском */
.tm-destination-label {
    margin: 0 0 8px;
    color: #FFFFFF !important;
    font-size: 15px;
    font-weight: 700;
    line-height: 1.4;
}

/* Скругление только компонента выбора направления */
.st-key-tm_destination_search iframe {
    display: block;
    border: 0 !important;
    border-radius: 14px !important;
    clip-path: inset(0 round 14px);
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

# Стиль кнопок только для этой страницы.
# Он добавляется после основного CSS и не меняет поле поиска DaData.
st.markdown(
    """
    <style>
    /* Обычные кнопки Streamlit */
    .stButton > button,
    .stFormSubmitButton > button {
        border: 1px solid rgba(255, 255, 255, 0.26) !important;
        border-radius: 15px !important;

        background: linear-gradient(
            135deg,
            rgba(255, 255, 255, 0.20),
            rgba(148, 163, 184, 0.13)
        ) !important;

        color: #F8FAFC !important;
        font-weight: 700 !important;

        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.25),
            inset 0 -1px 0 rgba(15, 23, 42, 0.22),
            0 8px 22px rgba(0, 0, 0, 0.20) !important;

        backdrop-filter: blur(16px) saturate(140%);
        -webkit-backdrop-filter: blur(16px) saturate(140%);

        transition:
            transform 180ms ease,
            background 180ms ease,
            border-color 180ms ease,
            box-shadow 180ms ease !important;
    }

    /* Основное действие: создание маршрута */
    .stFormSubmitButton > button {
        min-height: 52px !important;
        border-color: rgba(165, 243, 252, 0.38) !important;

        background: linear-gradient(
            135deg,
            rgba(34, 211, 238, 0.24),
            rgba(99, 102, 241, 0.22)
        ) !important;
    }

    /* Навигационная кнопка «Главное меню» */
    section[data-testid="stMain"] a[data-testid="stPageLink-NavLink"],
    [data-testid="stPageLink-NavLink"] {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;

        min-height: 46px !important;
        padding: 0.68rem 1rem !important;

        border: 1px solid rgba(255, 255, 255, 0.26) !important;
        border-radius: 15px !important;

        background: linear-gradient(
            135deg,
            rgba(255, 255, 255, 0.20),
            rgba(148, 163, 184, 0.13)
        ) !important;

        color: #F8FAFC !important;
        text-decoration: none !important;
        font-size: 0.95rem !important;
        font-weight: 700 !important;

        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.25),
            inset 0 -1px 0 rgba(15, 23, 42, 0.22),
            0 8px 22px rgba(0, 0, 0, 0.20) !important;

        backdrop-filter: blur(16px) saturate(140%);
        -webkit-backdrop-filter: blur(16px) saturate(140%);
    }

    section[data-testid="stMain"] a[data-testid="stPageLink-NavLink"] p,
    [data-testid="stPageLink-NavLink"] p {
        margin: 0 !important;
        color: #F8FAFC !important;
        font-weight: 700 !important;
    }

    /* Hover-эффект */
    .stButton > button:hover,
    .stFormSubmitButton > button:hover,
    section[data-testid="stMain"] a[data-testid="stPageLink-NavLink"]:hover,
    [data-testid="stPageLink-NavLink"]:hover {
        transform: translateY(-1px) !important;
        border-color: rgba(186, 230, 253, 0.52) !important;

        background: linear-gradient(
            135deg,
            rgba(103, 232, 249, 0.26),
            rgba(167, 139, 250, 0.21)
        ) !important;

        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.34),
            0 12px 28px rgba(34, 211, 238, 0.13),
            0 8px 20px rgba(0, 0, 0, 0.23) !important;
    }

    .stButton > button:active,
    .stFormSubmitButton > button:active {
        transform: scale(0.985) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

auth.render_main_menu_button()

st.markdown(
    '<div class="tm-page-eyebrow">TravelMind AI</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<h1 class="tm-page-title">✈️ Спланировать поездку</h1>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="tm-page-description">
        Расскажите о будущем путешествии — AI составит персональный маршрут,
        рассчитает примерный бюджет и предложит варианты проживания.
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="tm-info-card">
        ✦ Используется пресет <b>{ai.PROMPT_VERSION}</b> ·
        модель <b>{st.secrets.get("LLM_MODEL", "deepseek-chat")}</b> ·
        максимальная длительность маршрута: <b>{ai.MAX_DAYS} дней</b>.
    </div>
    """,
    unsafe_allow_html=True,
)

def reset_new_trip_form() -> None:
    """
    Очищает одноразовые данные формы после создания маршрута
    или при нажатии «Создать ещё одну поездку».
    """
    keys_to_remove = [
        "trip_idea_prefill",
        "trip_idea_destination",
        "trip_idea_selected_title",
        "trip_destination",
        "trip_notes",
        "destination_searchbox_restored",
    ]

    for key in keys_to_remove:
        st.session_state.pop(key, None)

    # Возвращаем календарь к стандартному диапазону.
    current_day = date.today()

    st.session_state["trip_dates"] = (
        current_day + timedelta(days=14),
        current_day + timedelta(days=17),
    )



# ==========================================================
# ЭКРАН ПОСЛЕ УСПЕШНОГО СОЗДАНИЯ МАРШРУТА
# ==========================================================

generated_trip_id = st.session_state.get("generated_trip_id")

if generated_trip_id:
    tokens_in = st.session_state.get("generated_tokens_in")
    tokens_out = st.session_state.get("generated_tokens_out")

    st.markdown(
        """
        <div class="tm-ready-card">
            <div class="tm-ready-icon">🗺️</div>
            <div class="tm-ready-title">Маршрут готов!</div>
            <div class="tm-ready-text">
                AI-маршрут сохранён в ваших путешествиях.
                Откройте его, чтобы посмотреть план по дням, карту,
                рекомендации и бюджет.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if tokens_in is not None and tokens_out is not None:
        st.caption(
            f"Использовано токенов: {tokens_in} вход / {tokens_out} выход."
        )

    st.write("")

    open_column, new_column = st.columns(2)

    with open_column:
        if st.button(
            "🗺️ Открыть готовый маршрут",
            type="primary",
            use_container_width=True,
            key="open_generated_trip",
        ):
            from address_background import start_address_lookup
    
            opened_trip_id = int(generated_trip_id)
    
            auth.remember_trip(opened_trip_id)
    
            # Запускаем уточнение адресов в фоне.
            # Открытие страницы не ждёт завершения запросов DaData.
            try:
                start_address_lookup(
                    trip_id=opened_trip_id,
                    user_id=user_id,
                    api_key=str(
                        st.secrets.get("DADATA_API_KEY", "") or ""
                    ),
                )
            except Exception:
                # Проблема с запуском уточнения адресов
                # не должна мешать открытию маршрута.
                import logging
    
                logging.getLogger(__name__).exception(
                    "Не удалось запустить уточнение адресов "
                    "для поездки %s",
                    opened_trip_id,
                )
    
            reset_new_trip_form()
    
            st.session_state.pop("generated_trip_id", None)
            st.session_state.pop("generated_tokens_in", None)
            st.session_state.pop("generated_tokens_out", None)
    
            st.switch_page("pages/3_trip_detail.py")
    with new_column:
        if st.button(
            "✨ Создать ещё одну поездку",
            use_container_width=True,
            key="create_another_trip",
        ):
            reset_new_trip_form()

            st.session_state.pop("generated_trip_id", None)
            st.session_state.pop("generated_tokens_in", None)
            st.session_state.pop("generated_tokens_out", None)

            st.rerun()

    st.stop()

# ==========================================================
# ЭКРАН ОШИБКИ ГЕНЕРАЦИИ
# ==========================================================

failed_trip = st.session_state.get("failed_trip_generation")
generation_error = str(
    st.session_state.get("trip_generation_error") or ""
).strip()

if isinstance(failed_trip, dict):
    st.error(
        "Не удалось создать маршрут. "
        "Ваши параметры сохранены — их не нужно вводить заново."
    )

    if generation_error:
        st.caption(
            f"Техническая информация: {generation_error[:500]}"
        )

    retry_column, back_column = st.columns(2)

    with retry_column:
        if st.button(
            "🔄 Попробовать ещё раз",
            type="primary",
            use_container_width=True,
            key="retry_trip_generation",
        ):
            # Возвращаем прежние параметры в очередь генерации.
            st.session_state["pending_trip_generation"] = failed_trip
            st.session_state.pop("failed_trip_generation", None)
            st.session_state.pop("trip_generation_error", None)
            st.rerun()

    with back_column:
        if st.button(
            "✏️ Вернуться к параметрам",
            use_container_width=True,
            key="return_to_trip_form",
        ):
            # Параметры формы пользователь может изменить вручную.
            st.session_state.pop("failed_trip_generation", None)
            st.session_state.pop("trip_generation_error", None)
            st.rerun()

    st.stop()


# ==========================================================
# ОТЛОЖЕННАЯ ГЕНЕРАЦИЯ МАРШРУТА
# ==========================================================

pending_trip = st.session_state.get("pending_trip_generation")

if isinstance(pending_trip, dict):
    generation_stage = "подготовка запроса"

    try:
        with st.spinner(
            "✦ AI анализирует предпочтения и составляет маршрут… "
            "обычно это занимает 20–60 секунд."
        ):
            generation_stage = "сборка AI-запроса"

            user_prompt = ai.build_prompt(
                dest=str(pending_trip["destination"]).strip(),
                start=pending_trip["start"].isoformat(),
                end=pending_trip["end"].isoformat(),
                days=int(pending_trip["days"]),
                budget=pending_trip["budget"],
                curr=pending_trip["currency"],
                people=pending_trip["people"],
                style=pending_trip["style"],
                pace=pending_trip["pace"],
                interests=pending_trip["interests"],
                notes=pending_trip["notes"],
            )

            generation_stage = "обращение к AI-модели"
            result = ai.generate(user_prompt)

            generation_stage = "проверка ответа AI"
            data = result["data"]

            # Базовая проверка структуры до записи в БД.
            validation_errors = ai.validate(data)

            if validation_errors:
                raise ValueError(
                    "AI вернул маршрут с неполной структурой: "
                    + " ".join(validation_errors[:5])
                )

            generation_stage = "сохранение маршрута"
            trip_id = db.save_trip(
                user_id,
                {
                    "title": data.get("title", "Поездка"),
                    "destination": pending_trip["destination"],
                    "start_date": pending_trip["start"].isoformat(),
                    "end_date": pending_trip["end"].isoformat(),
                    "budget": pending_trip["budget"],
                    "currency": pending_trip["currency"],
                    "people": pending_trip["people"],
                },
                json.dumps(data, ensure_ascii=False),
            )

            generation_stage = "создание плана расходов"
            db.init_expenses_from_plan(trip_id, data)

    except Exception as error:
        # Сохраняем исходные параметры, чтобы пользователь мог
        # повторить именно тот же запрос одной кнопкой.
        st.session_state["failed_trip_generation"] = pending_trip
        st.session_state.pop("pending_trip_generation", None)

        error_text = str(error).strip() or error.__class__.__name__

        st.session_state["trip_generation_error"] = (
            f"Этап: {generation_stage}. "
            f"Причина: {error_text[:450]}"
        )

        st.rerun()

    # Успех: форма ещё не создана в этом запуске Streamlit,
    # поэтому её ключи можно очистить безопасно.
    reset_new_trip_form()

    st.session_state.pop("pending_trip_generation", None)
    st.session_state.pop("failed_trip_generation", None)
    st.session_state.pop("trip_generation_error", None)

    st.session_state["generated_trip_id"] = int(trip_id)
    st.session_state["generated_tokens_in"] = result.get("tokens_in", 0)
    st.session_state["generated_tokens_out"] = result.get("tokens_out", 0)

    auth.remember_trip(trip_id)

    st.rerun()

# ==========================================================
# ФОРМА СОЗДАНИЯ ПОЕЗДКИ
# ==========================================================



PACES = {
    "Спокойный": "slow",
    "Средний": "medium",
    "Насыщенный": "fast",
}

INTERESTS = [
    "история",
    "музеи",
    "архитектура",
    "искусство",
    "театры и концерты",
    "местная кухня",
    "рестораны высокой кухни",
    "кофейни и десерты",
    "уличная еда",
    "винные дегустации",
    "природа",
    "национальные парки",
    "озёра и водопады",
    "горы и треккинг",
    "море и пляжи",
    "активный спорт",
    "велосипедные маршруты",
    "экскурсии и гиды",
    "фотография",
    "видовые площадки",
    "шопинг",
    "рынки и локальные товары",
    "ночная жизнь",
    "бары и коктейли",
    "фестивали и события",
    "религиозные места",
    "современные районы",
    "уютные нетуристические места",
    "спа и wellness",
    "йога и медитация",
    "семейный отдых",
    "развлечения для детей",
    "романтические места",
    "бизнес и нетворкинг",
    "экология и осознанный туризм",
]
# Даты сохраняются в session_state, поэтому выбор в календаре
# не сбрасывается во время работы со страницей.
today = date.today()
default_start = today + timedelta(days=14)
default_end = today + timedelta(days=17)

if "trip_dates" not in st.session_state:
    st.session_state["trip_dates"] = (
        default_start,
        default_end,
    )

def find_destination_options(search_term):
    """Подсказки DaData и возможность оставить свой текст."""
    query = str(search_term or "").strip()

    if not query:
        return []

    options = []
    seen = set()

    if len(query) >= 3:
        suggestions = dadata.search_cities(query)

        for suggestion in suggestions:
            label = str(suggestion.get("label") or "").strip()

            if label and label.casefold() not in seen:
                seen.add(label.casefold())

                # Первый элемент — подпись в списке.
                # Второй элемент — значение, которое получит Python.
                options.append((label, label))

    # Ручное направление выбирается в том же выпадающем списке.
    # Второе поле ввода не требуется.
    options.append(
        (f"Использовать мой текст: «{query}»", query)
    )

    return options

# ==========================================================
# ==========================================================
# ПРЕДЗАПОЛНЕНИЕ ИЗ МОДУЛЯ «ИДЕИ ДЛЯ ПОЕЗДКИ»
# ==========================================================

# streamlit-searchbox использует служебный словарь в session_state.
# Удаляем только некорректное старое строковое значение, если оно осталось
# от предыдущих версий страницы.
searchbox_state = st.session_state.get(
    "destination_searchbox_restored"
)

if searchbox_state is not None and not isinstance(
    searchbox_state,
    dict,
):
    st.session_state.pop(
        "destination_searchbox_restored",
        None,
    )

# Данные приходят только один раз со страницы «Идеи для поездки».
trip_idea_prefill = st.session_state.pop(
    "trip_idea_prefill",
    None,
)

if isinstance(trip_idea_prefill, dict):
    idea_destination = str(
        trip_idea_prefill.get("destination") or ""
    ).strip()

    idea_notes = str(
        trip_idea_prefill.get("notes") or ""
    ).strip()

    idea_title = str(
        trip_idea_prefill.get("title") or ""
    ).strip()

    # Нельзя записывать строку в key streamlit-searchbox:
    # компонент хранит по нему служебный dict.
    if idea_destination:
        st.session_state["trip_idea_destination"] = idea_destination
        st.session_state["trip_destination"] = idea_destination

    # Обычное текстовое поле безопасно заполняется через key.
    if idea_notes:
        st.session_state["trip_notes"] = idea_notes

    if idea_title:
        st.session_state["trip_idea_selected_title"] = idea_title





# ==========================================================
# ОСНОВНЫЕ ПАРАМЕТРЫ И ПОИСК НАПРАВЛЕНИЯ
# ==========================================================

st.subheader("📍 Основные параметры")

selected_idea_title = st.session_state.pop(
    "trip_idea_selected_title",
    "",
)

if selected_idea_title:
    st.info(
        f"✨ Вы выбрали идею: «{selected_idea_title}». "
        "Направление и пожелания уже добавлены. "
        "При необходимости их можно изменить."
    )

st.markdown(
    '<div class="tm-destination-label">Куда отправляемся?</div>',
    unsafe_allow_html=True,
)

with st.container(key="tm_destination_search"):
    selected_destination = st_searchbox(
        search_function=find_destination_options,
        label="",
        placeholder="Город, регион или посёлок",
        key="destination_searchbox_restored",
    )

# Если пользователь выбрал вариант в DaData — он приоритетнее.
searchbox_destination = (
    selected_destination.strip()
    if isinstance(selected_destination, str)
    else ""
)

# Если направление пришло из AI-идеи — используем его,
# пока пользователь не выберет другой вариант в DaData.
idea_destination = str(
    st.session_state.get("trip_idea_destination") or ""
).strip()

dest = searchbox_destination or idea_destination

if dest:
    st.session_state["trip_destination"] = dest

st.caption(
    "Выберите подсказку или пункт «Использовать мой текст». "
    "Поиск в DaData начинается после трёх символов."
)

if st.button(
    "🧭 Пока не знаете, куда поехать? Найти идеи",
    use_container_width=True,
    key="open_trip_ideas",
):
    # Убираем экран результата предыдущего маршрута.
    st.session_state.pop("generated_trip_id", None)
    st.session_state.pop("generated_tokens_in", None)
    st.session_state.pop("generated_tokens_out", None)
    st.session_state.pop("pending_trip_generation", None)

    # Убираем старые результаты AI-подбора идей:
    # «Подходящие направления», карточки и счётчики токенов.
    st.session_state.pop("trip_ideas_result", None)
    st.session_state.pop("trip_ideas_tokens_in", None)
    st.session_state.pop("trip_ideas_tokens_out", None)

    # Страховочный флаг: страница идей повторит очистку при открытии.
    st.session_state["clear_trip_ideas_on_open"] = True

    st.switch_page("pages/4_trip_ideas.py")


if idea_destination and not searchbox_destination:
    st.info(
        f"📍 Выбрано направление из AI-идеи: "
        f"«{idea_destination}»."
    )


# ==========================================================
# ФОРМА СОЗДАНИЯ МАРШРУТА
# ==========================================================

with st.form("plan_form"):
    st.subheader("📅 Даты поездки")

    dates = st.date_input(
        "Даты поездки",
        min_value=today,
        format="DD/MM/YYYY",
        key="trip_dates",
        help=(
            "Нажмите первую дату — это начало поездки. "
            "Затем нажмите вторую дату — это окончание."
        ),
    )

    st.write("")

    st.subheader("💳 Бюджет и формат поездки")

    column_3, column_4, column_5 = st.columns(3)

    with column_3:
        budget = st.number_input(
            "Общий бюджет",
            min_value=1000,
            value=10000,
            step=1000,
        )

    with column_4:
        curr = st.selectbox(
            "Валюта",
            ["RUB", "USD", "EUR"],
        )

    with column_5:
        people = st.number_input(
            "Путешественников",
            min_value=1,
            max_value=10,
            value=2,
        )

    style = st.selectbox(
        "Какой формат отдыха вам ближе?",
        [
            "Сбалансированный",
            "Бюджетный",
            "Комфорт / люкс",
            "Культурный",
            "Активный",
            "Гастрономический",
            "С детьми",
            "Романтический",
        ],
    )

    pace = st.radio(
        "Темп путешествия",
        list(PACES),
        index=1,
        horizontal=True,
    )

    st.write("")

    st.subheader("✨ Предпочтения")

    interests = st.multiselect(
        "Что вам интересно?",
        INTERESTS,
        default=["история", "местная кухня"],
        placeholder="Выберите интересы",
        help=(
            "Выберите несколько интересов — AI использует их "
            "при создании маршрута и подборе активностей."
        ),
    )

    notes = st.text_area(
        "Особые пожелания",
        placeholder=(
            "Например: без долгих пеших прогулок, "
            "вегетарианское питание, интересуют видовые площадки."
        ),
        key="trip_notes",
    )

    st.write("")

    submitted = st.form_submit_button(
        "✨ Создать маршрут с AI",
        use_container_width=True,
    )


# ==========================================================

# ==========================================================
# ОБРАБОТКА ОТПРАВКИ ФОРМЫ
# ==========================================================

if not submitted:
    st.stop()


# ==========================================================
# ВАЛИДАЦИЯ ВВОДА
# ==========================================================

if not dest.strip():
    st.info(
        "📍 Сначала выберите направление поездки. Введите город, "
        "регион или посёлок в поле выше, затем выберите подсказку "
        "либо пункт «Использовать мой текст»."
    )
    st.stop()

if not isinstance(dates, (list, tuple)) or len(dates) != 2:
    st.info(
        "📅 Выберите дату начала и дату окончания путешествия, "
        "чтобы TravelMind мог составить маршрут."
    )
    st.stop()

start, end = dates
days = (end - start).days + 1

if days < 1 or days > ai.MAX_DAYS:
    st.info(
        f"📅 Выберите поездку продолжительностью "
        f"от 1 до {ai.MAX_DAYS} дней."
    )
    st.stop()


# ==========================================================
# СОХРАНЕНИЕ ПАРАМЕТРОВ И ПЕРЕЗАПУСК
# ==========================================================

# Не вызываем AI прямо здесь: форма уже отрисована.
# Сохраняем параметры и запускаем отдельный прогон Streamlit,
# где будет отображаться только spinner, без повторной формы.
st.session_state["pending_trip_generation"] = {
    "destination": dest.strip(),
    "start": start,
    "end": end,
    "days": days,
    "budget": budget,
    "currency": curr,
    "people": people,
    "style": style,
    "pace": PACES[pace],
    "interests": ", ".join(interests) or "любые",
    "notes": notes.strip() or "нет",
}

st.rerun()
