"""Tests para descuentos.py: cubre rangos de descuento, validaciones y redondeo."""
import pytest

from descuentos import calculate_discount, apply_discount


class TestCalculateDiscount:
    """Agrupa los tests de calculate_discount por tipo de comportamiento."""

    @pytest.mark.parametrize(
        "price, expected_discount",
        [
            (0, 0.0),        # límite inferior: precio cero no debe dar descuento
            (99.99, 0.0),    # justo bajo el límite de 100, debe seguir en 0%
            (100, 0.05),     # límite inferior inclusive del rango 5%
            (499.99, 0.05),  # justo bajo el límite de 500, debe seguir en 5%
            (500, 0.10),     # límite inferior inclusive del rango 10%
            (999.99, 0.10),  # justo bajo el límite de 1000, debe seguir en 10%
            (1000, 0.15),    # límite inferior inclusive del rango 15%
            (5000, 0.15),    # valor muy por encima del límite superior, sigue en 15%
        ],
    )
    def test_calculate_discount_price_ranges_return_expected_percentage(
        self, price, expected_discount
    ):
        # Protege contra errores de off-by-one en los límites de cada rango
        assert calculate_discount(price) == expected_discount

    def test_calculate_discount_accepts_int_type(self):
        # Verifica que enteros (no solo floats) sean aceptados sin error
        assert calculate_discount(200) == 0.05

    def test_calculate_discount_negative_price_raises_value_error(self):
        # Protege la validación explícita de precios negativos
        with pytest.raises(ValueError, match="no puede ser negativo"):
            calculate_discount(-1)

    @pytest.mark.parametrize(
        "invalid_price",
        [
            "100",       # string numérico no debe ser aceptado implícitamente
            None,        # None no es un número
            [100],       # tipos compuestos deben rechazarse
            True,        # bool es subclase de int pero está explícitamente excluido
            False,       # idem, para cubrir ambos valores booleanos
        ],
    )
    def test_calculate_discount_invalid_type_raises_type_error(self, invalid_price):
        # Protege la validación de tipo, incluyendo el caso especial de bool
        with pytest.raises(TypeError, match="debe ser un número"):
            calculate_discount(invalid_price)


class TestApplyDiscount:
    """Agrupa los tests de apply_discount: cálculo final y propagación de errores."""

    @pytest.mark.parametrize(
        "price, expected_final_price",
        [
            (50, 50.0),        # sin descuento, el precio final es igual al original
            (200, 190.0),      # 5% de descuento sobre 200
            (600, 540.0),      # 10% de descuento sobre 600
            (1000, 850.0),     # 15% de descuento sobre 1000
        ],
    )
    def test_apply_discount_returns_expected_final_price(
        self, price, expected_final_price
    ):
        # Protege la composición correcta entre calculate_discount y el cálculo final
        assert apply_discount(price) == expected_final_price

    def test_apply_discount_rounds_to_two_decimals(self):
        # Protege el redondeo explícito a 2 decimales ante resultados con más dígitos
        result = apply_discount(333.33)
        assert result == round(333.33 * 0.95, 2)
        assert len(str(result).split(".")[-1]) <= 2

    def test_apply_discount_propagates_value_error_for_negative_price(self):
        # Verifica que apply_discount no silencie la validación de calculate_discount
        with pytest.raises(ValueError, match="no puede ser negativo"):
            apply_discount(-10)

    def test_apply_discount_propagates_type_error_for_invalid_type(self):
        # Verifica que apply_discount no silencie la validación de tipo
        with pytest.raises(TypeError, match="debe ser un número"):
            apply_discount("invalid")