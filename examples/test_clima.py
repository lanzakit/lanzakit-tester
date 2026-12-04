"""Tests para clima.py: cubren validación, parseo de respuesta y ramas del mensaje.

Se mockea urllib.request.urlopen para evitar llamadas de red reales.
"""

import json
from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest

from clima import get_temperature, weather_message


def make_fake_response(payload: dict) -> MagicMock:
    """Crea un objeto que simula la respuesta de urlopen (context manager)."""
    body = json.dumps(payload).encode("utf-8")
    fake = MagicMock()
    fake.read.return_value = body
    fake.__enter__.return_value = fake
    fake.__exit__.return_value = False
    return fake


@pytest.mark.parametrize("city", ["", "   ", "\t\n"])
def test_get_temperature_empty_city_raises_value_error(city):
    # Protege la validación temprana: ciudades vacías o solo espacios deben rechazarse
    # sin llegar a intentar una llamada de red.
    with pytest.raises(ValueError, match="La ciudad no puede estar vacía"):
        get_temperature(city)


@patch("clima.urllib.request.urlopen")
def test_get_temperature_empty_city_does_not_call_network(mock_urlopen):
    # Detecta una regresión donde la validación se mueva después de la llamada de red.
    with pytest.raises(ValueError):
        get_temperature("")
    mock_urlopen.assert_not_called()


@patch("clima.urllib.request.urlopen")
def test_get_temperature_parses_response_as_float(mock_urlopen):
    # Verifica que la temperatura se extrae del JSON y se convierte a float correctamente.
    mock_urlopen.return_value = make_fake_response({"temperatura": 18})
    result = get_temperature("Santiago")
    assert result == 18.0
    assert isinstance(result, float)


@patch("clima.urllib.request.urlopen")
def test_get_temperature_passes_city_in_url(mock_urlopen):
    # Protege que la ciudad se incluya correctamente codificada en la URL consultada.
    mock_urlopen.return_value = make_fake_response({"temperatura": 20.5})
    get_temperature("Buenos Aires")
    called_url = mock_urlopen.call_args[0][0]
    assert "ciudad=Buenos+Aires" in called_url
    assert called_url.startswith("https://api.example.com/clima?")


@patch("clima.urllib.request.urlopen")
def test_get_temperature_missing_key_raises_key_error(mock_urlopen):
    # Si la API cambia el esquema de respuesta y falta la clave "temperatura",
    # debe fallar explícitamente en vez de devolver un valor silencioso.
    mock_urlopen.return_value = make_fake_response({"otra_clave": 10})
    with pytest.raises(KeyError):
        get_temperature("Lima")


@patch("clima.urllib.request.urlopen")
def test_get_temperature_non_numeric_value_raises_value_error(mock_urlopen):
    # Si la API devuelve algo no convertible a float, debe propagarse el error
    # en vez de producir un resultado inválido silencioso.
    mock_urlopen.return_value = make_fake_response({"temperatura": "no-numero"})
    with pytest.raises(ValueError):
        get_temperature("Lima")


@pytest.mark.parametrize(
    "temp, expected_fragment",
    [
        (-5.0, "Hace frío"),
        (9.9, "Hace frío"),
        (10.0, "Clima agradable"),
        (24.9, "Clima agradable"),
        (25.0, "Hace calor"),
        (30.0, "Hace calor"),
    ],
)
@patch("clima.urllib.request.urlopen")
def test_weather_message_branches_by_temperature(mock_urlopen, temp, expected_fragment):
    # Cubre los límites exactos de las tres ramas (<10, <25, >=25) para detectar
    # regresiones en los umbrales de clasificación del clima.
    mock_urlopen.return_value = make_fake_response({"temperatura": temp})
    message = weather_message("Madrid")
    assert expected_fragment in message
    assert "Madrid" in message
    assert str(temp) in message


@patch("clima.urllib.request.urlopen")
def test_weather_message_propagates_empty_city_validation(mock_urlopen):
    # Asegura que weather_message no oculte la validación de get_temperature.
    with pytest.raises(ValueError):
        weather_message("")
    mock_urlopen.assert_not_called()