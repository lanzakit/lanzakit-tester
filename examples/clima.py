"""Ejemplo con red: consulta una API del clima con urllib.

La URL usa api.example.com (dominio reservado para documentación), así que
este archivo no apunta a ningún servicio real. En los tests hay que mockear
urllib.request.urlopen; nunca se debe llamar a la red de verdad.
"""

import json
import urllib.parse
import urllib.request

BASE_URL = "https://api.example.com/clima"


def get_temperature(city: str) -> float:
    """Consulta la API y devuelve la temperatura actual en grados Celsius."""
    if not city.strip():
        raise ValueError("La ciudad no puede estar vacía")
    url = f"{BASE_URL}?{urllib.parse.urlencode({'ciudad': city})}"
    with urllib.request.urlopen(url, timeout=5) as response:
        data = json.loads(response.read().decode("utf-8"))
    return float(data["temperatura"])


def weather_message(city: str) -> str:
    """Devuelve un mensaje según la temperatura de la ciudad."""
    temp = get_temperature(city)
    if temp < 10:
        return f"Hace frío en {city} ({temp} °C). Lleva abrigo."
    if temp < 25:
        return f"Clima agradable en {city} ({temp} °C)."
    return f"Hace calor en {city} ({temp} °C). Toma agua."
