"""Pruebas de regresión del analizador: corren sin interfaz gráfica."""
import os
import sys

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

import parser as P  # noqa: E402  (módulo del proyecto, no el de la stdlib)

EJEMPLOS = os.path.join(RAIZ, "ejemplos")


def analizar(nombre):
    with open(os.path.join(EJEMPLOS, nombre), encoding="utf-8") as f:
        return P.analizar_texto(f.read())


@pytest.mark.parametrize("nombre", [
    "catedra_ejemplo_valido.json",
    "equipo_ejemplo_1.json",
    "equipo_ejemplo_2.json",
])
def test_json_validos_no_tienen_errores(nombre):
    r = analizar(nombre)
    assert r["errores"] == []
    assert r["tokens"], "el lexer debería reconocer tokens"
    assert "<h" in r["html"], "debería generarse HTML a partir de los datos"


def test_json_con_errores_los_reporta():
    r = analizar("catedra_ejemplo_7_errores.json")
    assert r["errores_sintacticos"], "debe detectar la clave mal escrita 'identidad_equipe'"
    assert any("identidad_equipe" in e for e in r["errores_sintacticos"])
    # 'string' sin comillas se reporta como UNA secuencia inesperada, no letra por letra
    assert len(r["errores_lexicos"]) == 1
    assert "'string'" in r["errores_lexicos"][0]
    assert "Se encontraron errores" in r["html_final"]


def test_analisis_consecutivos_no_arrastran_estado():
    con_errores = analizar("catedra_ejemplo_7_errores.json")
    valido = analizar("catedra_ejemplo_valido.json")
    assert con_errores["errores"]
    assert valido["errores"] == []
    assert "Se encontraron errores" not in valido["html_final"]


def test_texto_vacio_no_rompe():
    r = P.analizar_texto("")
    assert r["errores"], "un texto vacío no es un JSON válido"


def test_valida_cargo_y_estado():
    texto = open(os.path.join(EJEMPLOS, "catedra_ejemplo_valido.json"), encoding="utf-8").read()
    texto = texto.replace('"In progress"', '"en proceso"', 1)
    r = P.analizar_texto(texto)
    assert r["errores"], "un estado fuera de la lista permitida debe reportarse"
