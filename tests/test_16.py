"""Pruebas del capítulo 16: espacio libre, ruido, BER, Doppler y el
laboratorio del balance de enlace."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap16
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import enlace as E

REPO = Path(__file__).resolve().parents[1]


def test_distancia_oblicua_limites():
    assert E.distancia_oblicua(500, 90) == pytest.approx(500)
    r = E.R_T + 500
    assert E.distancia_oblicua(500, 0) == pytest.approx(
        math.sqrt(r ** 2 - E.R_T ** 2))


def test_espacio_libre_friis():
    """Friis con antenas isótropas: Pr/Pt = (λ/4πd)²; 6 dB al doblar d
    y 6 dB al doblar f."""
    l1 = E.perdida_espacio_libre(1000, 437e6)
    assert E.perdida_espacio_libre(2000, 437e6) - l1 == pytest.approx(
        20 * math.log10(2), abs=1e-9)
    assert E.perdida_espacio_libre(1000, 874e6) - l1 == pytest.approx(
        20 * math.log10(2), abs=1e-9)
    # área efectiva de una isótropa: λ²/4π
    lam = E.longitud_onda(437e6)
    assert E.area_efectiva(0, 437e6) == pytest.approx(
        lam ** 2 / (4 * math.pi))


def test_ruido():
    assert E.K_B_DB == pytest.approx(-228.6, abs=0.05)
    assert E.t_receptor(0) == pytest.approx(0)
    assert E.t_receptor(3.0103) == pytest.approx(290, rel=1e-3)
    # sin cable ni receptor, T_sis = T_ant
    assert E.t_sistema(150, 0, 0) == pytest.approx(150)
    # un cable antes del receptor siempre empeora
    assert E.t_sistema(150, 1, 2) > E.t_sistema(150, 1, 0)


def test_ber_y_shannon():
    assert E.ber_bpsk(9.59) == pytest.approx(1e-5, rel=0.05)
    assert E.ber_fsk_nc(0) == pytest.approx(0.5 * math.exp(-0.5))
    assert E.ebn0_requerida(1e-5, "fsk_nc") > E.ebn0_requerida(1e-5)
    assert E.limite_shannon() == pytest.approx(-1.592, abs=1e-3)


def test_balance_cierra():
    b = E.balance(437e6, 1.0, 0.0, 500, 90, 14.0, 400.0, 9600, 13.4)
    # C/N₀ = PIRE − L + G/T + 228,6
    assert b["cn0_dbhz"] == pytest.approx(
        b["pire_dbw"] - b["perdidas_db"] + b["gt_dbk"] + 228.6, abs=0.05)
    assert b["ebn0_db"] == pytest.approx(b["cn0_dbhz"] - 10 * math.log10(
        9600))


def test_doppler_paso():
    """Velocidad radial: nula en el máximo y v·R/r en el horizonte de un
    paso cenital; el paso más alto tiene la mayor pendiente."""
    t, el, d, vr = E.paso(500, 90, 0, n=4001)
    assert abs(vr[2000]) < 1e-9
    r = E.R_T + 500
    assert abs(vr[0]) == pytest.approx(math.sqrt(E.MU / r) * E.R_T / r,
                                       rel=1e-6)
    assert el.max() == pytest.approx(90, abs=0.01)
    assert el[0] == pytest.approx(0, abs=1e-6)
    # derivada numérica de la distancia = velocidad radial
    assert np.allclose(np.gradient(d, t)[100:-100], vr[100:-100],
                       atol=2e-3)
    p90 = np.max(np.abs(np.gradient(vr, E.paso(500, 90, 0, 4001)[0])))
    t45, _, _, v45 = E.paso(500, 45, 0, n=4001)
    assert p90 > np.max(np.abs(np.gradient(v45, t45)))


def test_laboratorio_y_calculos():
    subprocess.run([sys.executable, "-I",
                    str(REPO / "laboratorios/16_balance.py")],
                   check=True, capture_output=True)
    L = json.loads((REPO / "resultados/16_balance.json").read_text())
    m = L["enlaces"]["uhf_bajada"]["margen_curva"]
    assert all(b >= a for a, b in zip(m, m[1:]))   # sube con ε
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap16.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert all(isinstance(v, str) for v in d.values())
    assert d["kb_db"].startswith("−228,6")


def test_parametricos():
    a = generar("16", "estudiante-a", True)
    assert a == generar("16", "estudiante-a", True)
    assert a != generar("16", "estudiante-b", True)
    for i in range(20):
        enun, sol = cap16.tasa_maxima(rng_de(f"x{i}", "16", "t"))
        assert "bit/s" in sol
