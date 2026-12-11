"""Pruebas del capítulo 21: datos por paso, cola, falsas alarmas,
tendencias, simulador de operaciones y ejercicios."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios.generar import generar
from misiones import operaciones as P

REPO = Path(__file__).resolve().parents[1]


def test_bytes_por_paso_y_cola():
    assert P.bytes_por_paso(30, 9600) == 0
    assert P.bytes_por_paso(130, 8000, 1.0, 30) == pytest.approx(1e5)
    q = P.cola([5, 5, 5], [3, 10, 1])
    assert list(q) == [2, 0, 4]


def test_falsas_alarmas_frente_a_montecarlo():
    """La fórmula n·(1 − p)·pᴺ frente a ruido simulado."""
    rng = np.random.default_rng(2026)
    x = rng.normal(size=1440 * 200)
    for n in (1, 2):
        sim = len(P.alarmas(x, lim_sup=2.0, persistencia=n)) / 200
        assert sim == pytest.approx(P.falsas_alarmas_dia(2.0, 1440, n),
                                    rel=0.1)


def test_q_normal():
    assert P.q_normal(0) == pytest.approx(0.5)
    assert P.q_normal(3) == pytest.approx(0.0013499, rel=1e-4)


def test_tendencia_exacta_y_cruce():
    a, b, eb = P.tendencia([0, 1, 2, 3], [8.0, 7.9, 7.8, 7.7])
    assert b == pytest.approx(-0.1) and eb == pytest.approx(0, abs=1e-12)
    assert P.cruce(a, b, 7.5) == pytest.approx(5)
    assert P.cruce(a, 0.1, 7.5) == math.inf


def test_atascado_y_reinicios():
    x = np.r_[np.random.default_rng(1).normal(size=100), np.full(40, 2.0)]
    assert P.atascado(x, 30) == 100
    assert P.reinicios([1, 2, 3, 1, 2, 0]) == [3, 5]


def test_escenarios_del_simulador():
    rng = np.random.default_rng(2026)
    nom = P.telemetria(3, "nominal", rng)
    assert P.reinicios(nom["uptime_s"]) == []
    assert P.atascado(nom["t_obc"]) is None
    mem = P.telemetria(6, "memoria", np.random.default_rng(2026))
    assert len(P.reinicios(mem["uptime_s"])) >= 1
    sen = P.telemetria(4, "sensor", np.random.default_rng(2026))
    assert P.atascado(sen["t_obc"]) is not None
    assert P.escenario_de_codigo("abc") == P.escenario_de_codigo(" ABC ")


def test_cap21_imprime_json():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap21.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["ls_mb"] == "32"
    assert all(isinstance(v, str) for v in d.values())


def test_parametricos_21():
    a = generar("21", "estudiante-a", True)
    assert a == generar("21", "estudiante-a", True)
    assert a != generar("21", "estudiante-b", True)


def test_kit_ia_cap21():
    err = json.loads((REPO / "ia/errores/cap21.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("21-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap, f"{i} no está en la tabla del capítulo"
    filas = (REPO / "ia/tarjetas/cap21.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
