"""Pruebas del capítulo 20: vibración, Miles, pruebas sin fallos,
salas limpias, vacío térmico y ejercicios."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap20
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import ait as A

REPO = Path(__file__).resolve().parents[1]


def test_grms_gevs_coincide_con_la_tabla():
    """Los grms integrados reproducen los de las tablas de GEVS."""
    assert A.grms(A.GEVS_CALIF) == pytest.approx(14.1, abs=0.05)
    assert A.grms(A.GEVS_ACEPT) == pytest.approx(10.0, abs=0.05)
    assert A.grms(A.GEVS_MANO_OBRA) == pytest.approx(6.8, abs=0.05)
    # calificación = aceptación + 3 dB → √2 en grms
    r = A.grms(A.GEVS_CALIF) / A.grms(A.GEVS_ACEPT)
    assert r == pytest.approx(math.sqrt(2), rel=2e-3)


def test_grms_tramo_plano_y_pendiente_menos_uno():
    assert A.grms([(10, 0.1), (110, 0.1)]) == pytest.approx(math.sqrt(10))
    # b = −1: ASD = 1/f entre 1 y e → ∫ = 1
    assert A.grms([(1.0, 1.0), (math.e, 1 / math.e)]) == pytest.approx(1)


def test_senal_tiene_el_asd_pedido():
    _, x = A.senal_aleatoria(A.GEVS_CALIF, 30, 8192, np.random.default_rng(1))
    assert x.std() == pytest.approx(A.grms(A.GEVS_CALIF), rel=0.01)


def test_miles_frente_a_simulacion():
    """Respuesta simulada de un oscilador frente a la ecuación de Miles."""
    rng = np.random.default_rng(2026)
    _, x = A.senal_aleatoria(A.GEVS_CALIF, 60, 8192, rng)
    y = A.respuesta(x, 8192, 300.0, 1 / 40)
    assert y.std() == pytest.approx(A.miles(300, 20, 0.16), rel=0.03)


def test_transmisibilidad_limites():
    assert A.transmisibilidad(0.0, 100, 0.05) == pytest.approx(1)
    assert A.transmisibilidad(100.0, 100, 0.05) == pytest.approx(
        math.sqrt(1 + 0.01) / 0.1, rel=1e-6)
    assert A.transmisibilidad(1e4, 100, 0.05) < 0.1


def test_pruebas_sin_fallos():
    assert A.pruebas_necesarias(0.95, 0.90) == 45
    n = A.pruebas_necesarias(0.9, 0.9)
    assert A.fiabilidad_demostrada(n, 0.9) >= 0.9
    assert A.fiabilidad_demostrada(n - 1, 0.9) < 0.9


def test_iso14644():
    assert A.iso14644(8, 0.5) == pytest.approx(3.52e6, rel=2e-3)
    assert A.iso14644(7, 0.5) / A.iso14644(8, 0.5) == pytest.approx(0.1)


def test_tvac_tiende_a_la_camisa():
    ts = np.arange(0, 30 * 3600, 10.0)
    ent = np.full_like(ts, 50.0)
    t = A.simular_tvac(ts, ent, 4.0, 900, 0.85, 0.156)
    assert t[-1] == pytest.approx(50.0, abs=0.1)
    tau = A.tau_radiativa(4.0, 900, 0.85, 0.156, 293.15)
    assert 3000 < tau < 6000


def test_cap20_imprime_json():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap20.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["grms_calif"] == "14,14 grms"
    assert d["sr_n_95_90"] == "45"
    assert all(isinstance(v, str) for v in d.values())


def test_parametricos_20():
    a = generar("20", "estudiante-a", True)
    assert a == generar("20", "estudiante-a", True)
    assert a != generar("20", "estudiante-b", True)
    for i in range(30):
        enun, sol = cap20.sin_fallos(rng_de(f"z{i}", "20", "sin_fallos"))
        assert "n = ln" in sol


def test_kit_ia_cap20():
    err = json.loads((REPO / "ia/errores/cap20.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("20-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap, f"{i} no está en la tabla del capítulo"
    filas = (REPO / "ia/tarjetas/cap20.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
