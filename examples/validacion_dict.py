"""Ejemplo de validación de un diccionario recibido desde una API."""


def validate_user(payload: dict[str, object]) -> dict[str, str | int]:
    """Valida las claves y los tipos de un usuario antes de usarlo en el sistema."""
    if not isinstance(payload, dict):
        raise TypeError("El usuario debe ser un diccionario")

    required = ("name", "age")
    missing = [key for key in required if key not in payload]
    if missing:
        raise ValueError(f"Faltan claves obligatorias: {', '.join(missing)}")

    name = payload["name"]
    age = payload["age"]
    if not isinstance(name, str):
        raise TypeError("name debe ser texto")
    if not isinstance(age, int) or isinstance(age, bool):
        raise TypeError("age debe ser un entero")

    normalized_name = name.strip()
    if not normalized_name:
        raise ValueError("name no puede estar vacío")
    if not 0 <= age <= 120:
        raise ValueError("age debe estar entre 0 y 120")

    return {"name": normalized_name, "age": age}
