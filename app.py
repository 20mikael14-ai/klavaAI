import streamlit as st
from openai import OpenAI

# ============ НАСТРОЙКИ ============
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    API_KEY = "ВСТАВЬ_КЛЮЧ_ОТ_GEMINI"

BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
MODEL = "gemini-flash-latest"
# ==================================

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
                max_tokens=4096,
                reasoning_effort="low",
            )
            for chunk in stream:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta.content or ""
                full_response += delta
                placeholder.markdown(full_response + "▌")

            # Если поток вдруг вернул пустоту — пробуем обычный запрос
            if not full_response.strip():
                resp = client.chat.completions.create(
                    model=MODEL,
                    messages=st.session_state.messages,
                    stream=False,
                    max_tokens=4096,
                    reasoning_effort="low",
                )
                full_response = resp.choices[0].message.content or ""

            placeholder.markdown(full_response if full_response.strip() else "…")
        except Exception as e:
            st.error(f"Ошибка: {e}")

    if full_response.strip():
        st.session_state.messages.append(
            {"role": "assistant", "content": full_response}
        )
