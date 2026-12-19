import streamlit as st
from openai import OpenAI

# ============ НАСТРОЙКИ ============
# Ключ API берётся из секретов Streamlit (см. инструкцию ниже).
# Если хочешь для теста вставить ключ прямо сюда — раскомментируй строку ниже:
# API_KEY = "ВСТАВЬ_СВОЙ_КЛЮЧ_ОТ_GEMINI"

try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    API_KEY = "ВСТАВЬ_КЛЮЧ_ОТ_GEMINI_ИЛИ_НАСТРОЙ_СЕКРЕТ"

BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
MODEL = "gemini-flash-latest"

# --- DEEPSEEK (когда понадобится — закомментируй Gemini выше и раскомментируй это) ---
# BASE_URL = "https://api.deepseek.com"
# MODEL = "deepseek-chat"
# ====================================

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

st.set_page_config(page_title="Klavas", layout="centered")
st.title("Klavas")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Напиши сообщение..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""
        try:
stream = client.chat.completions.create(
    model=MODEL,
    messages=st.session_state.messages,
    stream=True,
    max_tokens=4096,          # Увеличиваем лимит, чтобы хватило и на размышления, и на ответ
    reasoning_effort="low",   # Просим модель размышлять меньше
)
            for chunk in stream:
                delta = chunk.choices[0].delta.content or ""
                full_response += delta
                placeholder.markdown(full_response + "▌")
            placeholder.markdown(full_response)
        except Exception as e:
            st.error(f"Ошибка: {e}")

    if full_response:
        st.session_state.messages.append(
            {"role": "assistant", "content": full_response}
        )
