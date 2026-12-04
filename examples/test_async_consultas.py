"""Tests para async_consultas.py: consultas individuales, conjunto y errores."""

import asyncio

import pytest
from async_consultas import fetch_metric, fetch_metrics


def test_fetch_metric_returns_name_and_value():
    result = asyncio.run(fetch_metric("visitas", delay=0))

    assert result == {"name": "visitas", "value": 7}


def test_fetch_metrics_preserves_input_order():
    results = asyncio.run(fetch_metrics(["ventas", "visitas"], delay=0))

    assert [item["name"] for item in results] == ["ventas", "visitas"]
    assert [item["value"] for item in results] == [6, 7]


def test_fetch_metrics_returns_empty_list_without_names():
    assert asyncio.run(fetch_metrics([], delay=0)) == []


@pytest.mark.parametrize("name", ["", "   "])
def test_fetch_metric_rejects_empty_names(name):
    with pytest.raises(ValueError, match="no puede estar vacío"):
        asyncio.run(fetch_metric(name))


def test_fetch_metric_rejects_negative_delay():
    with pytest.raises(ValueError, match="retardo no puede ser negativo"):
        asyncio.run(fetch_metric("visitas", delay=-0.01))
