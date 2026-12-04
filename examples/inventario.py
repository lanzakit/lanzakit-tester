"""Ejemplo con archivos: leer y escribir un CSV de productos."""

import csv
from pathlib import Path

FIELDS = ["producto", "stock"]
LOW_STOCK = 5


def read_inventory(path: str | Path) -> dict[str, int]:
    """Lee un CSV con columnas producto,stock y devuelve un dict."""
    with open(path, newline="", encoding="utf-8") as f:
        return {row["producto"]: int(row["stock"]) for row in csv.DictReader(f)}


def write_inventory(path: str | Path, inventory: dict[str, int]) -> None:
    """Escribe el inventario en un CSV con encabezado."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for product, stock in inventory.items():
            writer.writerow({"producto": product, "stock": stock})


def stock_status(stock: int) -> str:
    """Clasifica el stock: error si es negativo, sin stock, bajo o suficiente."""
    if stock < 0:
        raise ValueError("El stock no puede ser negativo")
    if stock == 0:
        return "sin stock"
    if stock <= LOW_STOCK:
        return "stock bajo"
    return "ok"


def products_to_restock(path: str | Path) -> list[str]:
    """Devuelve, en orden alfabético, los productos sin stock o con stock bajo."""
    inventory = read_inventory(path)
    return sorted(p for p, s in inventory.items() if stock_status(s) != "ok")
