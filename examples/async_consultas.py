"""Ejemplo async: varias consultas simuladas con asyncio."""

import asyncio


async def fetch_metric(name: str, delay: float = 0.01) -> dict[str, object]:
    """Simula una consulta y devuelve el nombre junto con un valor calculado."""
    if not name.strip():
        raise ValueError("El nombre de la métrica no puede estar vacío")
    if delay < 0:
        raise ValueError("El retardo no puede ser negativo")
    await asyncio.sleep(delay)
    return {"name": name, "value": len(name)}


async def fetch_metrics(
    names: list[str], delay: float = 0.01
) -> list[dict[str, object]]:
    """Ejecuta varias consultas concurrentemente y conserva el orden de entrada."""
    return await asyncio.gather(*(fetch_metric(name, delay) for name in names))
