"""Pruebas del capítulo 19: ecuación del cohete, tobera ideal,
propulsión eléctrica y maniobras."""
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from ejercicios.generar import generar
from misiones import propulsion as P

REPO = Path(__file__).resolve().parents[1]


def test_tsiolkovski_ida_y_vuelta():
    m = P.masa_propulsante(100, 220, 5)
    assert P.delta_v(220, 5, 5 - m) == pytest.approx(100)
    # Δv pequeño: m ≈ m₀·Δv/vₑ
    assert P.masa_propulsante(1, 220, 5) == pytest.approx(
        5 / (P.G0 * 220), rel=1e-3)


def test_tobera_ideal():
    # gas monoatómico ideal, expansión infinita: vₑ = √(5RT/M)
    ve = P.v_salida_ideal(5 / 3, 0.039948, 300)
    assert ve == pytest.approx(math.sqrt(5 * P.R_GAS * 300 / 0.039948))
    # el N₂ ideal está en el rango de la NASA para gas frío (40-110 s)
    assert 40 < P.isp_ideal(1.4, 0.0280134, 293, 0.01) < 110
    assert P.isp_ideal(1.4, 0.028, 293, 1.0) == pytest.approx(0)


def test_electrica_potencia_del_chorro():
    f = P.empuje_electrico(10, 1500, 1.0)
    assert f * P.G0 * 1500 / 2 == pytest.approx(10)


def test_hohmann_y_perigeo():
    assert P.dv_hohmann(500, 500) == pytest.approx(0, abs=1e-9)
    # Hohmann de 100 km: Δv ≈ v·Δr/(2r) para Δr ≪ r
    dv = P.dv_hohmann(450, 550)
    v = P.v_circular(500)
    assert dv == pytest.approx(v * 100 / (2 * (P.R_T + 500)), rel=0.02)
    assert P.dv_bajar_perigeo(550, 400) < P.dv_hohmann(550, 400)


def test_clohessy_wiltshire():
    x, y = P.separacion_cw(0.1, 450, 0)
    assert x == 0 and y == 0
    n = math.sqrt(P.MU / (P.R_T + 450) ** 3)
    t = 2 * math.pi / n
    x, y = P.separacion_cw(0.1, 450, t)
    assert x == pytest.approx(0, abs=1e-9)
    assert y == pytest.approx(-3 * 0.1 * t)


def test_arrastre_crece_con_actividad():
    b = 46.6
    v = [P.dv_arrastre_anual(450, b, e) for e in ("bajo", "medio",
                                                  "alto")]
    assert v[0] < v[1] < v[2]


def test_laboratorio_y_calculos():
    subprocess.run([sys.executable, "-I",
                    str(REPO / "laboratorios/19_presupuesto_dv.py")],
                   check=True, capture_output=True)
    L = json.loads((REPO / "resultados/19_presupuesto_dv.json")
                   .read_text())
    m = L["escenarios"]["medio"]["propulsores"]
    assert (m["gas frío N₂"]["masa_kg"] > m["monopropulsante verde"]
            ["masa_kg"] > m["electrospray"]["masa_kg"])
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap19.py")],
                       capture_output=True, text=True, check=True)
    assert json.loads(r.stdout)["g0"] == "9,80665 m/s²"


def test_parametricos():
    a = generar("19", "estudiante-a", True)
    assert a == generar("19", "estudiante-a", True)
    assert a != generar("19", "estudiante-b", True)
