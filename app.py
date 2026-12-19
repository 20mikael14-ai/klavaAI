import html
import time
import uuid
import streamlit as st
import streamlit.components.v1 as components
from openai import OpenAI

# ================= НАСТРОЙКИ API =================
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    API_KEY = "ВСТАВЬ_КЛЮЧ_ОТ_GEMINI"

BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
MODEL = "gemini-flash-latest"

# --- DEEPSEEK (на будущее: раскомментируй и закомментируй Gemini выше) ---
# API_KEY = st.secrets.get("DEEPSEEK_API_KEY", "ВСТАВЬ_КЛЮЧ_ОТ_DEEPSEEK")
# BASE_URL = "https://api.deepseek.com"
# MODEL = "deepseek-chat"
# =================================================

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

st.set_page_config(
    page_title="Klavas",
    page_icon="🐋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ================= CSS (1:1 DEEPSEEK DARK) =================
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    .stApp {
        background-color: #161618;
        color: #e6e7ea;
    }
    header[data-testid="stHeader"] { display: none !important; }
    #MainMenu, footer { visibility: hidden !important; }

    /* Скрываем стандартную шапку сайдбара */
    [data-testid="stSidebarHeader"] { display: none !important; }

    [data-testid="stSidebar"] {
        background-color: #1b1c20;
        border-right: 1px solid #26272c;
        width: 270px !important;
        min-width: 270px !important;
    }
    [data-testid="stSidebar"] > div:first-child {
        width: 270px !important;
    }
    [data-testid="stSidebarUserContent"] {
        padding: 0 !important;
        height: 100vh;
        display: flex;
        flex-direction: column;
    }

    /* Основная область */
    .block-container {
        max-width: 800px !important;
        padding: 0 24px 190px 24px !important;
        margin: 0 auto !important;
    }
    [data-testid="stMain"] {
        background-color: #161618;
    }
    [data-testid="stMainBlockContainer"] {
        padding-top: 0 !important;
    }

    /* Верхняя панель чата */
    .ds-topbar {
        position: sticky;
        top: 0;
        z-index: 50;
        background-color: #161618;
        height: 56px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0 8px;
        margin-bottom: 8px;
    }
    .ds-topbar-title {
        font-size: 15px;
        font-weight: 500;
        color: #d6d8e0;
    }
    .ds-topbar-icons {
        color: #8f93a3;
        font-size: 16px;
        display: flex;
        gap: 14px;
    }

    /* Сайдбар: логотип */
    .ds-logo-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 14px 16px 10px 16px;
    }
    .ds-logo {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 21px;
        font-weight: 700;
        color: #4d6bfe;
        letter-spacing: -0.3px;
    }
    .ds-logo svg {
        width: 26px;
        height: 26px;
    }
    .ds-logo-icons {
        display: flex;
        gap: 10px;
        color: #8a8e9e;
    }

    /* Кнопка Новый чат */
    .st-key-btn_new_chat {
        padding: 0 12px !important;
        margin-bottom: 8px;
    }
    .st-key-btn_new_chat button {
        width: 100% !important;
        height: 40px !important;
        border-radius: 12px !important;
        background-color: #2a2b31 !important;
        border: 1px solid #3b3d47 !important;
        color: #eceef4 !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        justify-content: center !important;
        padding: 0 12px !important;
        transition: background 0.15s ease;
    }
    .st-key-btn_new_chat button:hover {
        background-color: #33353d !important;
        border-color: #4a4d5a !important;
    }

    /* Заголовки групп в сайдбаре */
    .ds-group-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 12px 16px 6px 16px;
        font-size: 12px;
        color: #7a7e8c;
    }

    /* Строки чатов в сайдбаре */
    .ds-chat-row {
        padding: 0 8px !important;
    }
    .ds-chat-row [data-testid="stHorizontalBlock"] {
        gap: 2px !important;
        align-items: center !important;
    }
    .ds-chat-row .stButton button {
        width: 100%;
        text-align: left !important;
        justify-content: flex-start !important;
        background: transparent !important;
        border: none !important;
        border-radius: 10px !important;
        color: #c4c7d2 !important;
        font-size: 13.5px !important;
        font-weight: 400 !important;
        padding: 7px 10px !important;
        min-height: 36px !important;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }
    .ds-chat-row .stButton button:hover {
        background-color: #24262c !important;
        color: #ffffff !important;
    }
    .ds-chat-row .stButton button[kind="primary"] {
        background-color: #2b2d35 !important;
        color: #ffffff !important;
        font-weight: 500 !important;
    }
    /* Кнопка троеточия */
    .ds-dots button {
        background: transparent !important;
        border: none !important;
        color: #8b8f9e !important;
        font-size: 15px !important;
        padding: 0 !important;
        min-height: 28px !important;
        height: 28px !important;
        width: 28px !important;
        border-radius: 6px !important;
        justify-content: center !important;
    }
    .ds-dots button:hover {
        background-color: #2b2d35 !important;
        color: #fff !important;
    }

    /* Профиль внизу сайдбара */
    .ds-profile {
        margin-top: auto;
        padding: 12px 16px 16px 16px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-top: 1px solid #24252a;
    }
    .ds-profile-left {
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .ds-avatar {
        width: 30px;
        height: 30px;
        border-radius: 50%;
        background: linear-gradient(135deg, #4d6bfe, #7b5cff);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 13px;
        font-weight: 600;
        color: #fff;
    }
    .ds-profile-name {
        font-size: 13.5px;
        color: #d8dae2;
        font-weight: 500;
    }

    /* Сообщения пользователя (справа) */
    .ds-user-row {
        display: flex;
        justify-content: flex-end;
        margin: 18px 0 14px 0;
    }
    .ds-user-bubble {
        background-color: #2a2c34;
        color: #f0f1f5;
        padding: 11px 16px;
        border-radius: 16px;
        max-width: 78%;
        font-size: 14.5px;
        line-height: 1.55;
        word-wrap: break-word;
    }

    /* Сообщения ассистента */
    .ds-assistant-row {
        display: flex;
        gap: 12px;
        margin: 16px 0 10px 0;
        align-items: flex-start;
    }
    .ds-bot-avatar {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        background-color: #1f2333;
        border: 1px solid #333952;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        margin-top: 2px;
        color: #4d6bfe;
        font-size: 15px;
    }
    .ds-assistant-body {
        flex: 1;
        min-width: 0;
        font-size: 14.5px;
        line-height: 1.65;
        color: #e6e7ea;
    }
    .ds-assistant-body p { margin: 0 0 10px 0; }
    .ds-assistant-body ul, .ds-assistant-body ol {
        padding-left: 20px;
        margin: 6px 0 12px 0;
    }

    /* Код-блоки */
    .ds-assistant-body pre {
        background-color: #1e1f24 !important;
        border: 1px solid #2c2e37 !important;
        border-radius: 12px !important;
        padding: 14px !important;
        overflow-x: auto !important;
        margin: 12px 0 !important;
    }
    .ds-assistant-body code {
        font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace !important;
        font-size: 13px !important;
    }
    .ds-assistant-body :not(pre) > code {
        background-color: #23252c !important;
        padding: 2px 6px !important;
        border-radius: 5px !important;
        color: #dfe2ec !important;
    }

    /* Панель действий под ответом */
    .ds-msg-actions {
        display: flex;
        gap: 14px;
        color: #858999;
        font-size: 14px;
        margin-top: 6px;
        padding-bottom: 4px;
        user-select: none;
    }

    /* Нижняя фиксированная панель ввода */
    .st-key-input_dock {
        position: fixed !important;
        bottom: 0 !important;
        left: 270px !important;
        right: 0 !important;
        z-index: 9999 !important;
        background: linear-gradient(180deg, rgba(22,22,24,0) 0%, #161618 26%);
        padding: 14px 24px 8px 24px !important;
    }
    .st-key-input_dock > div {
        max-width: 780px;
        margin: 0 auto;
    }
    .st-key-input_dock [data-testid="stVerticalBlock"] {
        max-width: 780px;
        margin: 0 auto;
    }

    /* Сама коробка ввода */
    .st-key-input_box {
        background-color: #24252b !important;
        border: 1px solid #363844 !important;
        border-radius: 22px !important;
        padding: 14px 16px 10px 16px !important;
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.4) !important;
    }
    .st-key-input_box [data-testid="stTextArea"] {
        margin-bottom: 0 !important;
    }
    .st-key-input_box textarea {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        color: #f0f1f5 !important;
        font-size: 14.5px !important;
        line-height: 1.5 !important;
        padding: 0 !important;
        resize: none !important;
    }
    .st-key-input_box textarea::placeholder {
        color: #868a99 !important;
    }
    .st-key-input_box [data-baseweb="textarea"] {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }

    /* Кнопки-пилюли и отправка внутри коробки */
    .st-key-input_box [data-testid="stHorizontalBlock"] {
        gap: 8px !important;
        margin-top: 6px !important;
        align-items: center !important;
    }
    .st-key-btn_think button,
    .st-key-btn_search button {
        height: 30px !important;
        min-height: 30px !important;
        border-radius: 999px !important;
        padding: 0 12px !important;
        font-size: 12.5px !important;
        background-color: transparent !important;
        border: 1px solid #3f4250 !important;
        color: #b4b8c7 !important;
        font-weight: 400 !important;
        white-space: nowrap !important;
    }
    .st-key-btn_think button:hover,
    .st-key-btn_search button:hover {
        border-color: #5a5e70 !important;
        color: #fff !important;
    }
    .st-key-btn_think button[kind="primary"],
    .st-key-btn_search button[kind="primary"] {
        background-color: #25283a !important;
        border-color: #4d6bfe !important;
        color: #8fa2ff !important;
    }

    .st-key-btn_attach button {
        background: transparent !important;
        border: none !important;
        color: #9da1b0 !important;
        font-size: 16px !important;
        height: 32px !important;
        width: 32px !important;
        padding: 0 !important;
        min-height: 32px !important;
    }
    .st-key-btn_attach button:hover {
        color: #fff !important;
    }

    .st-key-btn_send button {
        background-color: #4d6bfe !important;
        border: none !important;
        color: #ffffff !important;
        border-radius: 50% !important;
        width: 34px !important;
        height: 34px !important;
        min-height: 34px !important;
        padding: 0 !important;
        font-size: 17px !important;
        font-weight: 600 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        box-shadow: 0 2px 10px rgba(77, 107, 254, 0.35);
    }
    .st-key-btn_send button:hover {
        background-color: #5f7bff !important;
    }

    /* Дисклеймер под полем ввода */
    .ds-disclaimer {
        text-align: center;
        font-size: 11px;
        color: #676b78;
        margin-top: 6px;
    }

    @media (max-width: 768px) {
        .st-key-input_dock { left: 0 !important; }
    }
</style>
""",
    unsafe_allow_html=True,
)

# ================= СОСТОЯНИЕ =================
if "chats" not in st.session_state:
    first_id = "main_chat"
    st.session_state.chats = {
        first_id: {
            "title": "Локальная нейросеть",
            "messages": [],
            "created_at": time.time(),
        }
    }
    st.session_state.current_chat = first_id

if "deep_think" not in st.session_state:
    st.session_state.deep_think = False
if "smart_search" not in st.session_state:
    st.session_state.smart_search = False

# ================= ОБРАБОТКА ОТПРАВКИ (до рендера виджетов) =================
if st.session_state.pop("trigger_send", False):
    text = st.session_state.get("user_input", "").strip()
    if text:
        st.session_state.user_input = ""
        chat = st.session_state.chats[st.session_state.current_chat]
        if chat["title"] == "Новый чат" and not chat["messages"]:
            short = text.replace("\n", " ")
            chat["title"] = short[:26] + ("…" if len(short) > 26 else "")
        chat["messages"].append({"role": "user", "content": text})
        st.session_state.need_ai = True

# ================= API ХЕЛПЕРЫ =================
def call_model(messages, stream=True, effort="low"):
    kwargs = {
        "model": MODEL,
        "messages": messages,
        "stream": stream,
        "max_tokens": 4096,
    }
    try:
        return client.chat.completions.create(**kwargs, reasoning_effort=effort)
    except Exception:
        return client.chat.completions.create(**kwargs)


# ================= САЙДБАР =================
with st.sidebar:
    st.markdown(
        """
        <div class="ds-logo-row">
            <div class="ds-logo">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M3 15C5.5 15 7 12.5 9.5 12.5C12 12.5 13.5 15.5 16 15.5C18.5 15.5 20.5 13 21 11.5C19 12.5 17.5 11 16 9.5C14.5 8 12 7.5 9.5 9C7 10.5 5.5 11 3 11.5V15Z" fill="#4d6bfe"/>
                    <circle cx="17.5" cy="7.5" r="1.2" fill="#4d6bfe"/>
                </svg>
                <span>klavas</span>
            </div>
            <div class="ds-logo-icons">🔍 &nbsp; ◫</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("＋  Новый чат", key="btn_new_chat"):
        new_id = str(uuid.uuid4())[:8]
        st.session_state.chats[new_id] = {
            "title": "Новый чат",
            "messages": [],
            "created_at": time.time(),
        }
        st.session_state.current_chat = new_id
        st.rerun()

    # Группировка чатов
    now = time.time()
    groups = {"Сегодня": [], "30 дней": [], "2026-11": []}

    for cid, cdata in st.session_state.chats.items():
        age = now - cdata.get("created_at", now)
        if age < 86400:
            groups["Сегодня"].append((cid, cdata))
        elif age < 86400 * 30:
            groups["30 дней"].append((cid, cdata))
        else:
            groups["2026-11"].append((cid, cdata))

    for group_name, items in groups.items():
        if not items:
            continue
        # В "Сегодня" показываем все, в исторических — чтобы список был похож и не пустовал
        st.markdown(
            f"""
            <div class="ds-group-header">
                <span>{group_name}</span>
                <span style="font-size:13px;">☰</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        for cid, cdata in reversed(items):
            is_active = cid == st.session_state.current_chat
            c1, c2 = st.columns([0.84, 0.16])
            with c1:
                label = cdata["title"]
                if st.button(
                    label,
                    key=f"chat_btn_{cid}",
                    type="primary" if is_active else "secondary",
                ):
                    st.session_state.current_chat = cid
                    st.rerun()
            with c2:
                with st.popover("⋯", use_container_width=False):
                    if st.button("Удалить чат", key=f"del_{cid}"):
                        if len(st.session_state.chats) > 1:
                            del st.session_state.chats[cid]
                            if st.session_state.current_chat == cid:
                                st.session_state.current_chat = next(
                                    iter(st.session_state.chats)
                                )
                        else:
                            st.session_state.chats[cid]["messages"] = []
                            st.session_state.chats[cid]["title"] = "Локальная нейросеть"
                        st.rerun()

    # Профиль внизу
    st.markdown(
        """
        <div class="ds-profile">
            <div class="ds-profile-left">
                <div class="ds-avatar">М</div>
                <div class="ds-profile-name">Микаэль</div>
            </div>
            <div style="color:#8a8e9e; font-size:16px;">⋯</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ================= ОСНОВНАЯ ОБЛАСТЬ =================
chat = st.session_state.chats[st.session_state.current_chat]

st.markdown(
    f"""
    <div class="ds-topbar">
        <div class="ds-topbar-title">{html.escape(chat["title"])}</div>
        <div class="ds-topbar-icons">↗</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Приветственный экран, если чат пуст
if not chat["messages"]:
    st.markdown(
        """
        <div style="text-align:center; margin-top:16vh;">
            <div style="font-size:2.2rem; font-weight:600; color:#f0f1f4;">klavas</div>
            <div style="margin-top:0.6rem; color:#858999; font-size:14.5px;">
                Задай любой вопрос — начнём диалог.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Отрисовка сообщений
for idx, msg in enumerate(chat["messages"]):
    if msg["role"] == "user":
        safe_text = html.escape(msg["content"]).replace("\n", "<br>")
        st.markdown(
            f"""
            <div class="ds-user-row">
                <div class="ds-user-bubble">{safe_text}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="ds-assistant-row">
                <div class="ds-bot-avatar">🐋</div>
                <div class="ds-assistant-body">
            """,
            unsafe_allow_html=True,
        )
        st.markdown(msg["content"])
        st.markdown(
            """
                </div>
            </div>
            <div class="ds-msg-actions" style="margin-left:40px;">
                <span>⧉</span><span>↻</span><span>👍</span><span>👎</span><span>🔊</span><span>↗</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

# Генерация ответа, если пришло новое сообщение
if st.session_state.get("need_ai"):
    st.session_state.need_ai = False
    effort = "high" if st.session_state.deep_think else "low"
    full_response = ""

    st.markdown(
        """
        <div class="ds-assistant-row">
            <div class="ds-bot-avatar">🐋</div>
            <div class="ds-assistant-body" id="stream_body">
        """,
        unsafe_allow_html=True,
    )
    placeholder = st.empty()

    try:
        stream = call_model(chat["messages"], stream=True, effort=effort)
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta.content or ""
            full_response += delta
            placeholder.markdown(full_response + "▌")

        if not full_response.strip():
            resp = call_model(chat["messages"], stream=False, effort=effort)
            full_response = resp.choices[0].message.content or ""

        if not full_response.strip():
            full_response = "Модель вернула пустой ответ. Попробуй ещё раз."

        placeholder.markdown(full_response)
    except Exception as e:
        placeholder.empty()
        st.error(f"Ошибка: {e}")

    if full_response.strip():
        chat["messages"].append({"role": "assistant", "content": full_response})

    st.markdown(
        """
            </div>
        </div>
        <div class="ds-msg-actions" style="margin-left:40px;">
            <span>⧉</span><span>↻</span><span>👍</span><span>👎</span><span>🔊</span><span>↗</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ================= ПАНЕЛЬ ВВОДА СНИЗУ =================
with st.container(key="input_dock"):
    with st.container(key="input_box"):
        st.text_area(
            "Сообщение",
            key="user_input",
            placeholder="Напиши сообщение...",
            height=68,
            label_visibility="collapsed",
        )

        c1, c2, c3, c4 = st.columns([1.45, 1.25, 0.35, 0.3])

        with c1:
            if st.button(
                "🧠 Глубокое мышление",
                key="btn_think",
                type="primary" if st.session_state.deep_think else "secondary",
            ):
                st.session_state.deep_think = not st.session_state.deep_think
                st.rerun()

        with c2:
            if st.button(
                "🌐 Умный поиск",
                key="btn_search",
                type="primary" if st.session_state.smart_search else "secondary",
            ):
                st.session_state.smart_search = not st.session_state.smart_search
                st.rerun()

        with c3:
            st.button("📎", key="btn_attach")

        with c4:
            if st.button("↑", key="btn_send", type="primary"):
                st.session_state.trigger_send = True
                st.rerun()

    st.markdown(
        '<div class="ds-disclaimer">Сгенерировано ИИ, только для справки</div>',
        unsafe_allow_html=True,
    )

# ================= JS: ENTER ДЛЯ ОТПРАВКИ И АВТОСКРОЛЛ =================
components.html(
    """
<script>
const doc = window.parent.document;

// Enter отправляет сообщение (Shift+Enter — перенос строки)
setInterval(() => {
    const ta = doc.querySelector('.st-key-user_input textarea');
    const btn = doc.querySelector('.st-key-btn_send button');
    if (ta && btn && !ta.dataset.enterBound) {
        ta.dataset.enterBound = '1';
        ta.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                btn.click();
            }
        });
    }

    // Автопрокрутка вниз при обновлении сообщений
    const main = doc.querySelector('[data-testid="stMain"]') || doc.querySelector('section.main');
    if (main) {
        main.scrollTop = main.scrollHeight;
    }
}, 300);
</script>
    """,
    height=0,
)
