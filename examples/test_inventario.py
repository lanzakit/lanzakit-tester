"""Tests para inventario.py: lectura/escritura de CSV y clasificación de stock."""

import csv

import pytest

from inventario import (
    FIELDS,
    LOW_STOCK,
    products_to_restock,
    read_inventory,
    stock_status,
    write_inventory,
)


@pytest.fixture
def csv_path(tmp_path):
    # Fixture que da una ruta temporal para no tocar el filesystem real del proyecto
    return tmp_path / "inventory.csv"


def test_read_inventory_parses_rows_into_dict(csv_path):
    # Protege el parseo básico: columnas correctas y conversión de stock a int
    csv_path.write_text("producto,stock\nmanzana,10\npera,3\n", encoding="utf-8")

    result = read_inventory(csv_path)

    assert result == {"manzana": 10, "pera": 3}


def test_read_inventory_empty_file_with_header_returns_empty_dict(csv_path):
    # Si solo hay encabezado, no debe fallar ni inventar entradas
    csv_path.write_text("producto,stock\n", encoding="utf-8")

    result = read_inventory(csv_path)

    assert result == {}


def test_read_inventory_missing_file_raises_file_not_found():
    # El código no maneja el caso de archivo inexistente, debe propagar la excepción de open()
    with pytest.raises(FileNotFoundError):
        read_inventory("ruta/que/no/existe.csv")


def test_read_inventory_non_numeric_stock_raises_value_error(csv_path):
    # La conversión int() es explícita; un stock no numérico debe romper con ValueError
    csv_path.write_text("producto,stock\nmanzana,abc\n", encoding="utf-8")

    with pytest.raises(ValueError):
        read_inventory(csv_path)


def test_write_inventory_creates_csv_with_header_and_rows(csv_path):
    # Protege el formato de salida: encabezado exacto definido en FIELDS y filas correctas
    inventory = {"manzana": 10, "pera": 0}

    write_inventory(csv_path, inventory)

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    assert rows[0] == FIELDS
    assert rows[1:] == [["manzana", "10"], ["pera", "0"]]


def test_write_inventory_empty_dict_writes_only_header(csv_path):
    # Un inventario vacío no debe generar filas de datos, solo el encabezado
    write_inventory(csv_path, {})

    content = csv_path.read_text(encoding="utf-8")

    assert content.strip() == "producto,stock"


def test_write_then_read_round_trip_preserves_data(csv_path):
    # Verifica que escribir y volver a leer produce el mismo dict (ida y vuelta consistente)
    inventory = {"manzana": 10, "pera": 3, "uva": 0}

    write_inventory(csv_path, inventory)
    result = read_inventory(csv_path)

    assert result == inventory


@pytest.mark.parametrize(
    "stock, expected",
    [
        (0, "sin stock"),  # límite exacto para "sin stock"
        (1, "stock bajo"),  # justo arriba del límite inferior
        (LOW_STOCK, "stock bajo"),  # límite exacto superior de "stock bajo"
        (LOW_STOCK + 1, "ok"),  # justo arriba del umbral, debe pasar a "ok"
        (100, "ok"),  # valor claramente alto, confirma rama "ok"
    ],
)
def test_stock_status_classifies_correctly_by_boundary(stock, expected):
    # Protege los límites exactos de clasificación (0, LOW_STOCK, LOW_STOCK+1)
    assert stock_status(stock) == expected


def test_stock_status_negative_raises_value_error():
    # El docstring declara explícitamente que stock negativo es un error
    with pytest.raises(ValueError, match="no puede ser negativo"):
        stock_status(-1)


def test_products_to_restock_returns_sorted_low_or_empty_products(csv_path):
    # Verifica filtrado (excluye "ok") y orden alfabético del resultado final
    csv_path.write_text(
        "producto,stock\n"
        "zanahoria,0\n"
        "manzana,100\n"
        "banana,3\n",
        encoding="utf-8",
    )

    result = products_to_restock(csv_path)

    assert result == ["banana", "zanahoria"]


def test_products_to_restock_all_ok_returns_empty_list(csv_path):
    # Si ningún producto está bajo o sin stock, la lista resultante debe estar vacía
    csv_path.write_text("producto,stock\nmanzana,100\npera,50\n", encoding="utf-8")

    result = products_to_restock(csv_path)

    assert result == []


def test_products_to_restock_negative_stock_propagates_value_error(csv_path):
    # products_to_restock reutiliza stock_status, por lo que debe propagar el ValueError
    csv_path.write_text("producto,stock\nmanzana,-5\n", encoding="utf-8")

    with pytest.raises(ValueError):
        products_to_restock(csv_path)