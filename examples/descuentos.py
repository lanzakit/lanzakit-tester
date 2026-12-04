"""Ejemplo de función pura: descuento según rango de precio."""


def calculate_discount(price: float) -> float:
    """Devuelve el porcentaje de descuento que corresponde a un precio.

    Rangos:
        - menos de 100: 0 %
        - de 100 a menos de 500: 5 %
        - de 500 a menos de 1000: 10 %
        - 1000 o más: 15 %

    Lanza ValueError si el precio es negativo y TypeError si no es un número.
    """
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        raise TypeError("El precio debe ser un número")
    if price < 0:
        raise ValueError("El precio no puede ser negativo")
    if price < 100:
        return 0.0
    if price < 500:
        return 0.05
    if price < 1000:
        return 0.10
    return 0.15


def apply_discount(price: float) -> float:
    """Devuelve el precio final con el descuento aplicado, redondeado a 2 decimales."""
    return round(price * (1 - calculate_discount(price)), 2)
