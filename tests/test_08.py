"""Pruebas del capítulo 8: perfiles de GEVS, Miles, simulación
temporal, choque, separación y ejercicios."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap08
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import lanzamiento as L

REPO = Path(__file__).resolve().parents[1]


def test_grms_gevs():
    # GSFC-STD-7000B, tablas 2.4-3 y 2.4-4: 14,1, 10,0 y 6,8 grms
    assert L.grms(L.GEVS_CALIF) == pytest.approx(14.1, abs=0.05)
    assert L.grms(L.GEVS_ACEPT) == pytest.approx(10.0, abs=0.05)
    assert L.grms(L.GEVS_MANO_OBRA) == pytest.approx(6.8, abs=0.05)
    # pendientes de ±6 dB/oct (±3 en mano de obra)
    assert L.pendiente_db_oct(*L.GEVS_CALIF[0], *L.GEVS_CALIF[1]) \
        == pytest.approx(6, abs=0.1)


def test_grms_plano_y_numerico():
    plano = [(20, 0.04), (2000, 0.04)]
    assert L.grms(plano) == pytest.approx(math.sqrt(0.04 * 1980))
    f = np.geomspace(20, 2000, 200001)
    num = math.sqrt(np.trapezoid(L.asd(L.GEVS_CALIF, f), f))
    assert num == pytest.approx(L.grms(L.GEVS_CALIF), rel=1e-4)


def test_miles_frente_a_integral():
    # en la meseta, lejos de los quiebros, Miles es casi exacta
    for fn in (150, 250, 400):
        assert L.miles(fn, 10, 0.16) == pytest.approx(
            L.respuesta_rms(L.GEVS_CALIF, fn, 10), rel=0.01)


def test_transmisibilidad_limites():
    assert L.transmisibilidad2(1e-3, 100, 10) == pytest.approx(1, rel=1e-6)
    assert L.transmisibilidad2(100, 100, 10) == pytest.approx(
        1 + 100, rel=1e-9)   # Q² + 1 en resonancia (aceleración absoluta)
    assert L.transmisibilidad2(1e4, 100, 10) < 0.05


def test_senal_tiene_el_grms_del_perfil():
    t, a = L.senal_aleatoria(L.GEVS_CALIF, 10.0, 10240.0)
    assert a.std() == pytest.approx(L.grms(L.GEVS_CALIF), rel=0.01)


def test_srs_medio_seno():
    # muy por debajo de 1/duración, el SRS tiende al área del pulso;
    # en el pico, el factor de amplificación de un medio seno < 2
    t, a = L.medio_seno(100.0, 1e-3)
    s = L.srs(t, a, [1000.0], 10)[0]
    assert 100 < s < 200


def test_cw():
    n = 1.1e-3
    x, y = L.cw(1.0, 0.0, n, 2 * math.pi / n)
    assert abs(x) < 1e-6 and abs(y) < 1e-6   # impulso radial: vuelve
    x, y = L.cw(0.0, 1.0, n, 2 * math.pi / n)
    assert y == pytest.approx(-3 * 2 * math.pi / n)   # deriva 3Δv·T
    x, y = L.cw(0.3, 0.4, n, 1.0)
    assert math.hypot(x, y) == pytest.approx(0.5, rel=1e-3)


def test_margen():
    assert L.margen(140, 100, 1.4) == pytest.approx(0)


def test_lab_y_cap08():
    sub = [sys.executable, "-I"]
    subprocess.run(sub + [str(REPO / "laboratorios/08_vibracion.py")],
                   check=True, capture_output=True)
    res = json.loads((REPO / "resultados/08_vibracion.json").read_text())
    s = res["simulacion"]
    assert s["resp_rms"] == pytest.approx(res["exacta"], rel=0.03)
    assert 0.001 < s["frac_3sigma"] < 0.005
    r = subprocess.run(sub + [str(REPO / "calculos/cap08.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["grms_calif"] == "14,14 grms"


def test_parametricos():
    a = generar("08", "estudiante-a", True)
    assert a == generar("08", "estudiante-a", True)
    assert a != generar("08", "estudiante-b", True)
    for i in range(20):
        for f in cap08.EJERCICIOS:
            enun, sol = f(rng_de(f"x{i}", "08", f.__name__))
            assert "_" not in enun and "a)" in sol


def test_kit_ia_cap08():
    err = json.loads((REPO / "ia/errores/cap08.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    assert "borrador IA" in err["autoria"]
    cap = next((REPO.parent / "capitulos").glob("08-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap
    filas = (REPO / "ia/tarjetas/cap08.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
