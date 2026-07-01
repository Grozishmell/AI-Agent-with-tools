import streamlit as st
import requests
from datetime import datetime
from google import genai
from google.genai import types


st.title("ИИ Агент с инструментами")
st.caption("Умеет узнавать дату/время и текущую погоду в любом городе")


def get_current_datetime() -> str:
    """Возвращает текущую дату и время.
    Используй, когда спрашивают какое сегодня число, день недели или который час."""
    print("[инструмент get_current_datetime вызван]")
    return datetime.now().strftime("%A, %d.%m.%Y, %H:%M")


def get_weather(city: str) -> str:
    """Возвращает текущую погоду в указанном городе.
    Используй, когда спрашивают про погоду, температуру или ветер в каком-либо городе.
    Аргумент city - название города в ИМЕНИТЕЛЬНОМ ПАДЕЖЕ и лучше по-английски,
    например "Moscow", "Murmansk", "Paris". Не передавай падежные формы
    вроде "Мурманске" или "Париже" - только базовое название."""
    print(f"[инструмент get_weather вызван, город: {city}]")

    # Превращаем название города в координаты (геокодинг)
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
    ).json()
    if not geo.get("results"):
        return f"Город '{city}' не найден."
    place = geo["results"][0]

    # По координатам запрашиваем погоду
    weather = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,wind_speed_10m",
        },
    ).json()

    cur = weather["current"]
    if not cur:
        return f"Не удалось получить погоду для города '{city}'."
    return f"{place['name']}: {cur['temperature_2m']}°C, ветер {cur['wind_speed_10m']} км/ч"


TOOLS = [get_current_datetime, get_weather]


# Клиент и чат создаются один раз
if "chat" not in st.session_state:
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    st.session_state.chat = client.chats.create(
        model="gemini-3.5-flash",
        config=types.GenerateContentConfig(tools=TOOLS),
    )
    st.session_state.messages = []


# Показываем историю
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["text"])


# Новое сообщение
if user_input := st.chat_input("Введи что-нибудь..."):
    st.session_state.messages.append({"role": "user", "text": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.spinner("Думаю..."):
        response = st.session_state.chat.send_message(user_input)

    st.session_state.messages.append({"role": "assistant", "text": response.text})
    with st.chat_message("assistant"):
        st.markdown(response.text)