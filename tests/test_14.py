"""Pruebas del capítulo 14: SECDED, SEU con depuración, TMR, buses
y laboratorio del FlatSat."""
import itertools
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios.generar import generar
from misiones import computador as C

REPO = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("k", [8, 16, 32])
def test_secded_corrige_uno_y_detecta_dos(k):
    rng = np.random.default_rng(k)
    datos = [int(b) for b in rng.integers(0, 2, k)]
    cw = C.secded_codificar(datos)
    assert len(cw) == k + C.n_paridad(k) + 1
    assert C.secded_decodificar(cw) == (datos, "ok")
    for i in range(len(cw)):
        mal = list(cw)
        mal[i] ^= 1
        d, e = C.secded_decodificar(mal)
        assert e == "corregido" and d == datos
    for i, j in itertools.combinations(range(len(cw)), 2):
        mal = list(cw)
        mal[i] ^= 1
        mal[j] ^= 1
        assert C.secded_decodificar(mal)[1] == "doble"


def test_n_paridad():
    assert [C.n_paridad(k) for k in (4, 8, 11, 32, 64)] == [3, 4, 4, 6, 7]


def test_p_doble_limites_y_serie():
    assert C.p_doble(39, 0.0, 1.0) == 0
    x = 39 * 1e-6 * 0.01
    assert C.p_doble(39, 1e-6, 0.01) == pytest.approx(x * x / 2, rel=1e-3)
    assert C.p_doble(39, 1.0, 100.0) == pytest.approx(1.0)


def test_depuracion_montecarlo_frente_a_formula():
    teo = C.errores_no_corregibles_anio(50000, 39, 1e-4, 1.0) * 2
    mc = C.montecarlo_dobles(50000, 39, 1e-4, 1.0, 730)
    assert mc == pytest.approx(teo, rel=0.1)


def test_tmr():
    assert C.fiab_tmr(0.5) == pytest.approx(0.5)
    assert C.fiab_tmr(0.9) > 0.9 and C.fiab_tmr(0.3) < 0.3
    assert C.votar(0b1010, 0b1010, 0b0110) == 0b1010


def test_buses():
    assert C.i2c_bits_lectura(6) == 84
    assert C.can_bits_max(8) == 135          # Davis et al. (2007)
    assert C.can_bits_max(0) == 55
    assert C.uart_tiempo(1, 115200) == pytest.approx(10 / 115200)


def test_lab14_y_calculos():
    subprocess.run([sys.executable, "-I",
                    str(REPO / "laboratorios/14_flatsat.py")],
                   check=True, capture_output=True)
    L = json.loads((REPO / "resultados/14_flatsat.json").read_text())
    assert L["sintetico"]
    # el ajuste recupera el desplazamiento del generador (35, −60, 20)
    assert np.allclose(L["offset_uT"], [35, -60, 20], atol=0.5)
    # Allan a 1 s ≈ densidad de ruido de la hoja de datos
    assert np.allclose(L["allan_1s_dps"], 0.015, rtol=0.25)
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap14.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["sec_32"] == "(39, 32)"
    assert all(isinstance(v, str) for v in d.values())


def test_parametricos_14():
    a = generar("14", "estudiante-a", True)
    assert a == generar("14", "estudiante-a", True)
    assert a != generar("14", "estudiante-b", True)


def test_kit_ia_cap14():
    err = json.loads((REPO / "ia/errores/cap14.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("14-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap
    filas = (REPO / "ia/tarjetas/cap14.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
