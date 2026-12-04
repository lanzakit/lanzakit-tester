# Ejemplos

Archivos Python cortos con los tests que generó Lanzakit Tester (`test_*.py`).
Cada uno muestra un patrón distinto, para que veas qué tipo de código funciona bien.

| Archivo | Qué patrón muestra | Tests | Cobertura |
|---------|--------------------|-------|-----------|
| [`descuentos.py`](descuentos.py) | Función pura con rangos, límites y validaciones (`ValueError`, `TypeError`) | 22 | 100 % |
| [`carrito.py`](carrito.py) | Clase con estado mutable entre operaciones (agregar, quitar, total, vaciar) | 19 | 100 % |
| [`clima.py`](clima.py) | Llamada HTTP con `urllib`, mockeada en los tests (sin red real) | 15 | 100 % |
| [`inventario.py`](inventario.py) | Lectura y escritura de CSV con `tmp_path` y varias ramas `if` | 16 | 100 % |
| [`hola_claude.py`](hola_claude.py) | Hola mundo con la Claude API (mock del cliente) | — | — |

Los números son de una corrida con la v0.2.1. Como los tests los genera una IA,
otra corrida puede dar una cantidad distinta.

Los tests son los que generó Lanzakit; solo se corrigió uno en `test_carrito.py`,
donde el comportamiento del precio no estaba documentado.

## Cómo reproducirlos

Desde la raíz del repo (las rutas relativas funcionan desde la v0.2.1):

```bash
python -c "from lanzakit_tester import generate_and_validate_tests as g; print(g('examples/descuentos.py')['summary'])"
```

Si `test_descuentos.py` ya existe, Lanzakit no lo sobrescribe: bórralo antes o pasa `overwrite=True`.

Para correr los tests ya generados:

```bash
python -m pytest examples -v
```

> `clima.py` apunta a `api.example.com`, un dominio reservado para documentación.
> Los tests mockean `urllib.request.urlopen`, así que nunca se llama a la red.
