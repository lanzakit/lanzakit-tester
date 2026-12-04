"""Tests para el carrito de compras definido en carrito.py."""
import pytest

from carrito import Cart


@pytest.fixture
def cart() -> Cart:
    # Carrito vacío fresco para cada test, evita estado compartido entre pruebas
    return Cart()


def test_init_creates_empty_items_dict(cart: Cart) -> None:
    # Protege contra cambios accidentales en el estado inicial del carrito
    assert cart.items == {}


def test_add_new_product_stores_price_and_quantity(cart: Cart) -> None:
    # Verifica que un producto nuevo se guarde con el precio y cantidad correctos
    cart.add("manzana", 10.0, 3)
    assert cart.items["manzana"] == (10.0, 3)


def test_add_default_quantity_is_one(cart: Cart) -> None:
    # Detecta regresión si se cambia el valor por defecto de quantity
    cart.add("pan", 5.0)
    assert cart.items["pan"] == (5.0, 1)


def test_add_existing_product_sums_quantity(cart: Cart) -> None:
    # Confirma que agregar un producto repetido acumula cantidad en vez de sobreescribir
    cart.add("manzana", 10.0, 2)
    cart.add("manzana", 10.0, 5)
    assert cart.items["manzana"] == (10.0, 7)


def test_add_existing_product_updates_price(cart: Cart) -> None:
    # Al repetir un producto se suma la cantidad y se guarda el último precio recibido
    cart.add("manzana", 10.0, 1)
    cart.add("manzana", 99.0, 1)
    assert cart.items["manzana"] == (99.0, 2)


@pytest.mark.parametrize("price", [-0.01, -1, -100.0])
def test_add_negative_price_raises_value_error(cart: Cart, price: float) -> None:
    # Protege la validación de precio negativo documentada en el código
    with pytest.raises(ValueError, match="precio no puede ser negativo"):
        cart.add("producto", price)


@pytest.mark.parametrize("quantity", [0, -1, -10])
def test_add_non_positive_quantity_raises_value_error(cart: Cart, quantity: int) -> None:
    # Protege la validación de cantidad <= 0 documentada en el código
    with pytest.raises(ValueError, match="cantidad debe ser mayor que cero"):
        cart.add("producto", 1.0, quantity)


def test_add_zero_price_is_allowed(cart: Cart) -> None:
    # El código solo rechaza precios negativos, precio 0 es un caso límite válido
    cart.add("muestra_gratis", 0.0, 1)
    assert cart.items["muestra_gratis"] == (0.0, 1)


def test_remove_existing_product_deletes_entry(cart: Cart) -> None:
    # Verifica que remove elimine completamente la entrada del diccionario
    cart.add("manzana", 10.0, 3)
    cart.remove("manzana")
    assert "manzana" not in cart.items


def test_remove_nonexistent_product_raises_key_error(cart: Cart) -> None:
    # Protege el comportamiento de error cuando se intenta quitar un producto inexistente
    with pytest.raises(KeyError, match="no está en el carrito"):
        cart.remove("inexistente")


def test_total_empty_cart_is_zero(cart: Cart) -> None:
    # Caso base: un carrito sin productos debe sumar cero
    assert cart.total() == 0.0


def test_total_sums_price_times_quantity_for_all_items(cart: Cart) -> None:
    # Verifica el cálculo correcto de la suma de precio * cantidad en múltiples productos
    cart.add("manzana", 10.0, 2)
    cart.add("pan", 5.0, 3)
    assert cart.total() == 35.0


def test_total_rounds_to_two_decimals(cart: Cart) -> None:
    # Protege el redondeo a 2 decimales documentado en la implementación
    cart.add("producto", 0.1, 3)
    assert cart.total() == 0.3


def test_clear_empties_all_items(cart: Cart) -> None:
    # Verifica que clear vacíe completamente el carrito sin dejar residuos
    cart.add("manzana", 10.0, 2)
    cart.add("pan", 5.0, 1)
    cart.clear()
    assert cart.items == {}
    assert cart.total() == 0.0


def test_clear_on_empty_cart_does_not_raise(cart: Cart) -> None:
    # Edge case: limpiar un carrito ya vacío no debe lanzar errores
    cart.clear()
    assert cart.items == {}