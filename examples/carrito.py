"""Ejemplo de clase con estado mutable: un carrito de compras."""


class Cart:
    """Carrito que guarda productos y cantidades entre operaciones."""

    def __init__(self) -> None:
        # nombre del producto -> (precio unitario, cantidad)
        self.items: dict[str, tuple[float, int]] = {}

    def add(self, name: str, price: float, quantity: int = 1) -> None:
        """Agrega un producto al carrito.

        Si el producto ya existe, suma la cantidad y actualiza al último precio.
        """
        if price < 0:
            raise ValueError("El precio no puede ser negativo")
        if quantity <= 0:
            raise ValueError("La cantidad debe ser mayor que cero")
        _, current = self.items.get(name, (price, 0))
        self.items[name] = (price, current + quantity)

    def remove(self, name: str) -> None:
        """Quita un producto completo del carrito."""
        if name not in self.items:
            raise KeyError(f"{name} no está en el carrito")
        del self.items[name]

    def total(self) -> float:
        """Suma precio por cantidad de todos los productos."""
        return round(sum(p * q for p, q in self.items.values()), 2)

    def clear(self) -> None:
        """Vacía el carrito."""
        self.items.clear()
