import uuid
import streamlit as st
from openai import OpenAI

# ================= НАСТРОЙКИ API =================
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    API_KEY = "ВСТАВЬ_КЛЮЧ_ОТ_GEMINI"

BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
MODEL = "gemini-flash-latest"

# --- DEEPSEEK (на будущее: закомментируй Gemini выше и раскомментируй это) ---
# API_KEY = st.secrets.get("DEEPSEEK_API_KEY", "ВСТАВЬ_КЛЮЧ_ОТ_DEEPSEEK")
# BASE_URL = "https://api.deepseek.com"
# MODEL = "deepseek-chat"
# =================================================

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

st.set_page_config(
    page_title="Klavas",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ================= СТИЛИ =================
st.markdown(
    """
<style>
    /* Фон и шрифты */
    .stApp {
        background-color: #141518;
        color: #e6e7ea;
    }
    header { background: transparent !important; }
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }

    /* Боковая панель */
    [data-testid="stSidebar"] {
        background-color: #1b1c21;
        border-right: 1px solid #2a2c33;
    }
    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1rem;
    }

    /* Кнопки в сайдбаре */
    [data-testid="stSidebar"] .stButton > button {
        width: 100%;
        border-radius: 12px;
        border: 1px solid transparent;
        background-color: transparent;
        color: #d1d3d8;
        text-align: left;
        justify-content: flex-start;
        padding: 0.55rem 0.85rem;
        font-weight: 400;
        transition: all 0.15s ease;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background-color: #262830;
        color: #ffffff;
        border-color: #323542;
    }
    /* Активный чат (primary) */
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background-color: #2c303c;
        color: #ffffff;
        border: 1px solid #3d4252;
        font-weight: 500;
    }

    /* Центральная область */
    .block-container {
        max-width: 820px;
        padding-top: 2rem;
        padding-bottom: 6rem;
        margin: 0 auto;
    }

    /* Сообщения */
    [data-testid="stChatMessage"] {
        background-color: transparent;
        padding: 0.4rem 0;
        gap: 0.8rem;
    }

    /* Нижняя панель с полем ввода */
    [data-testid="stBottom"] > div {
        background-color: #141518;
    }
    [data-testid="stChatInput"] {
        background-color: #1f2128 !important;
        border: 1px solid #343744 !important;
        border-radius: 18px !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
    }
    [data-testid="stChatInput"] textarea {
        color: #ffffff !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #7b7f8c !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ================= СОСТОЯНИЕ ЧАТОВ =================
if "chats" not in st.session_state:
    first_id = str(uuid.uuid4())[:8]
    st.session_state.chats = {
        first_id: {"title": "Новый чат", "messages": []}
    }
    st.session_state.current_chat = first_id


def new_chat():
    chat_id = str(uuid.uuid4())[:8]
    st.session_state.chats[chat_id] = {"title": "Новый чат", "messages": []}
    st.session_state.current_chat = chat_id


def ask_stream(messages):
    kwargs = {
        "model": MODEL,
        "messages": messages,
        "stream": True,
        "max_tokens": 4096,
    }
    try:
        return client.chat.completions.create(**kwargs, reasoning_effort="low")
    except Exception:
        return client.chat.completions.create(**kwargs)


def ask_sync(messages):
    kwargs = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "max_tokens": 4096,
    }
    try:
        return client.chat.completions.create(**kwargs, reasoning_effort="low")
    except Exception:
        return client.chat.completions.create(**kwargs)


# ================= БОКОВАЯ ПАНЕЛЬ =================
with st.sidebar:
    st.markdown(
        "<h2 style='margin-bottom:0.6rem; font-size:1.35rem;'>✨ Klavas</h2>",
        unsafe_allow_html=True,
    )

    if st.button("＋  Новый чат", key="btn_new_chat"):
        new_chat()
        st.rerun()

    st.markdown(
        "<div style='margin:0.8rem 0 0.4rem; font-size:0.78rem; color:#7b7f8c; "
        "text-transform:uppercase; letter-spacing:0.5px;'>Чаты</div>",
        unsafe_allow_html=True,
    )

    for chat_id, chat_data in reversed(list(st.session_state.chats.items())):
        is_active = chat_id == st.session_state.current_chat
        prefix = "▸ " if is_active else ""
        btn_type = "primary" if is_active else "secondary"
        if st.button(
            f"{prefix}{chat_data['title']}",
            key=f"chat_{chat_id}",
            type=btn_type,
        ):
            st.session_state.current_chat = chat_id
            st.rerun()

# ================= ОКНО ЧАТА =================
current_chat = st.session_state.chats[st.session_state.current_chat]
messages = current_chat["messages"]

if not messages:
    st.markdown(
        """
        <div style="text-align:center; margin-top:18vh;">
            <div style="font-size:2.4rem; font-weight:600; color:#f0f1f4;">Klavas</div>
            <div style="margin-top:0.7rem; color:#8b90a0; font-size:1rem;">
                Локальный чат с нейросетью. Напиши сообщение ниже.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    for msg in messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# ================= ВВОД СООБЩЕНИЯ =================
if prompt := st.chat_input("Напиши сообщение..."):
    if current_chat["title"] == "Новый чат":
        current_chat["title"] = prompt.strip()[:28] + (
            "…" if len(prompt.strip()) > 28 else ""
        )

    current_chat["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""
        try:
            stream = ask_stream(current_chat["messages"])
            for chunk in stream:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta.content or ""
                full_response += delta
                placeholder.markdown(full_response + "▌")

            if not full_response.strip():
                resp = ask_sync(current_chat["messages"])
                full_response = resp.choices[0].message.content or ""

            if not full_response.strip():
                full_response = "Модель вернула пустой ответ. Попробуй ещё раз."

            placeholder.markdown(full_response)
        except Exception as e:
            st.error(f"Ошибка: {e}")
            full_response = ""

    if full_response.strip():
        current_chat["messages"].append(
            {"role": "assistant", "content": full_response}
        )
    st.rerun()
