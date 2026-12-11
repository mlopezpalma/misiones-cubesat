"""Pruebas del capítulo 18: GSD, difracción, radiometría, SNR y
colisiones de AIS."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios.generar import generar
from misiones import carga_util as C

REPO = Path(__file__).resolve().parents[1]


def test_gsd_y_focal_inversas():
    f = C.focal_para(500, 5, 5)
    assert f == pytest.approx(500)
    assert C.gsd(500, 5, f) == pytest.approx(5)
    assert C.gsd(1000, 5, f) == pytest.approx(10)   # lineal con h


def test_airy_y_q():
    # radio de Airy en el suelo / GSD = 1,22·Q (misma óptica)
    h, lam, p, f, dd = 500, 0.65, 5.0, 500.0, 90.0
    assert C.airy_suelo(h, lam, dd) / C.gsd(h, p, f) == pytest.approx(
        1.22 * C.q_optica(lam, f / dd, p))


def test_espectro_solar():
    """El cuerpo negro integrado en todo el espectro da S y la ley de
    Wien sitúa el máximo cerca de 0,50 µm."""
    assert C.irradiancia_banda(0.1, 100, 4000) == pytest.approx(
        1360.8, rel=1e-3)
    lam = np.linspace(0.3e-6, 1e-6, 2001)
    pico = lam[np.argmax(C.planck(lam))]
    assert pico == pytest.approx(2.897771955e-3 / C.T_SOL, rel=1e-3)


def test_electrones_escalan():
    base = C.electrones(0.3, 0.45, 0.9, 90, 5, 500, 1e-3)
    assert C.electrones(0.6, 0.45, 0.9, 90, 5, 500, 1e-3) == \
        pytest.approx(2 * base)
    assert C.electrones(0.3, 0.45, 0.9, 45, 5, 500, 1e-3) == \
        pytest.approx(base / 4)


def test_snr_limites():
    assert C.snr(10000, 0) == pytest.approx(100)
    assert C.snr(4, 20) < 0.25


def test_aloha_y_huella():
    assert C.aloha_exito(0, 0.0267, 10) == 1
    # tráfico G = 0,5: el máximo de caudal de ALOHA sin ranuras
    assert C.aloha_exito(1, 0.5, 1) == pytest.approx(math.exp(-1))
    # huella a 500 km con ε = 0: arccos(R/r)·R
    r = C.R_T + 500
    assert C.radio_huella(500) == pytest.approx(
        C.R_T * math.acos(C.R_T / r))


def test_laboratorio_y_calculos():
    subprocess.run([sys.executable, "-I",
                    str(REPO / "laboratorios/18_camara.py")],
                   check=True, capture_output=True)
    L = json.loads((REPO / "resultados/18_camara.json").read_text())
    snr = [o["snr_ajuste"]["0.05"] for o in L["opciones"]]
    assert max(snr) - min(snr) < 1e-6   # limitado por el pozo
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap18.py")],
                       capture_output=True, text=True, check=True)
    assert json.loads(r.stdout)["focal"] == "500 mm"


def test_parametricos():
    a = generar("18", "estudiante-a", True)
    assert a == generar("18", "estudiante-a", True)
    assert a != generar("18", "estudiante-b", True)
