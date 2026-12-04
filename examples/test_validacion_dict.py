"""Tests para validacion_dict.py: claves, tipos y valores válidos."""

import pytest
from validacion_dict import validate_user


def test_validate_user_returns_normalized_user():
    assert validate_user({"name": "  Ana  ", "age": 30}) == {"name": "Ana", "age": 30}


def test_validate_user_ignores_extra_keys():
    payload = {"name": "Luis", "age": 25, "role": "admin"}

    assert validate_user(payload) == {"name": "Luis", "age": 25}


def test_validate_user_rejects_non_dict_payload():
    with pytest.raises(TypeError, match="debe ser un diccionario"):
        validate_user([("name", "Ana"), ("age", 30)])


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"name": "Ana"},
        {"age": 30},
    ],
)
def test_validate_user_rejects_missing_required_keys(payload):
    with pytest.raises(ValueError, match="Faltan claves obligatorias"):
        validate_user(payload)


def test_validate_user_rejects_non_string_name():
    with pytest.raises(TypeError, match="name debe ser texto"):
        validate_user({"name": 123, "age": 30})


@pytest.mark.parametrize("age", ["30", 30.5, True, None])
def test_validate_user_rejects_non_integer_age(age):
    with pytest.raises(TypeError, match="age debe ser un entero"):
        validate_user({"name": "Ana", "age": age})


def test_validate_user_rejects_blank_name():
    with pytest.raises(ValueError, match="name no puede estar vacío"):
        validate_user({"name": "   ", "age": 30})


@pytest.mark.parametrize("age", [-1, 121])
def test_validate_user_rejects_age_outside_range(age):
    with pytest.raises(ValueError, match="age debe estar entre 0 y 120"):
        validate_user({"name": "Ana", "age": age})
