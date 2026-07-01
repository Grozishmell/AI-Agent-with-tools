import streamlit as st
import requests

from datetime import datetime
from google import genai
from google.genai import types


client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])


def get_current_datetime() -> str:
    """Возвращает текущую дату и время.
    Используй, когда спрашивают какое сегодня число, день недели или который час."""
    print("[инструмент get_current_datetime вызван]")
    return datetime.now().strftime("%A, %d.%m.%Y, %H:%M")


def get_weather(city: str) -> str:
    """Возвращает текущую погоду в указанном городе.
    Используй, когда спрашивают про погоду, температуру или ветер в каком-либо городе.
    Аргумент city - название города, например "Париж" или "Moscow"."""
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
    return f"{place['name']}: {cur['temperature_2m']}°C, ветер {cur['wind_speed_10m']} км/ч"


response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Кто написал «Войну и мир»?",
    config=types.GenerateContentConfig(
        tools=[get_current_datetime, get_weather]
    ),
)


print(response.text)