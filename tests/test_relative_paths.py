"""Tests de v0.2.1: rutas relativas y pytest sin tests recolectados."""

from importlib import import_module
from unittest.mock import patch

import pytest


@pytest.fixture
def server():
    """Carga el servidor sin crear un cliente de red real."""
    with patch("anthropic.Anthropic"):
        return import_module("lanzakit_tester.server")


SOURCE = """def doble(n):
    return n * 2
"""

PASSING_TESTS = """from calc import doble


def test_doble():
    assert doble(2) == 4
"""

# Archivo válido pero sin ninguna función test_*: pytest sale con código 5
NO_TESTS = """from calc import doble


def helper():
    return doble(1)
"""


def _fake_generation(test_code):
    return {
        "file": "calc.py",
        "test_code": test_code,
        "tokens_used": {"input": 1, "output": 1},
    }


def test_relative_file_path_runs_generated_tests(server, tmp_path, monkeypatch):
    # Simula llamar la tool con una ruta relativa desde la raíz del proyecto
    (tmp_path / "examples").mkdir()
    (tmp_path / "examples" / "calc.py").write_text(SOURCE, encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    with patch.object(
        server, "generate_tests_for_file", return_value=_fake_generation(PASSING_TESTS)
    ):
        result = server.generate_and_validate_tests("examples/calc.py")

    assert result["execution"]["passed"] == 1
    assert result["execution"]["all_passed"] is True
    assert result["saved_to"] == str(tmp_path / "examples" / "test_calc.py")


def test_relative_save_to_runs_generated_tests(server, tmp_path, monkeypatch):
    (tmp_path / "examples").mkdir()
    (tmp_path / "examples" / "calc.py").write_text(SOURCE, encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    with patch.object(
        server, "generate_tests_for_file", return_value=_fake_generation(PASSING_TESTS)
    ):
        result = server.generate_and_validate_tests(
            "examples/calc.py", save_to="examples/test_doble.py"
        )

    assert result["execution"]["passed"] == 1
    assert result["saved_to"] == str(tmp_path / "examples" / "test_doble.py")


def test_summary_explains_when_no_tests_collected(server, tmp_path):
    source = tmp_path / "calc.py"
    source.write_text(SOURCE, encoding="utf-8")

    with patch.object(
        server, "generate_tests_for_file", return_value=_fake_generation(NO_TESTS)
    ):
        result = server.generate_and_validate_tests(str(source))

    expected = f"⚠️ pytest no encontró ningún test en {tmp_path / 'test_calc.py'}"
    assert result["summary"].startswith(expected)
    assert result["execution"]["all_passed"] is False
