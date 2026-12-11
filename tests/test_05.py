"""Pruebas del capítulo 5: atmósfera, decaimiento, vida orbital y
ejercicios."""
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from ejercicios import cap05
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import atmosfera as A
from misiones.orbita import MU, R_T

REPO = Path(__file__).resolve().parents[1]


def test_densidad_monotona_y_actividad():
    h = [200, 300, 400, 500, 600, 700, 800]
    for k in A.ESCENARIOS:
        rho = [float(A.densidad(x, k)) for x in h]
        assert all(a > b for a, b in zip(rho, rho[1:]))
    # el Sol activo calienta y expande la termosfera: más densidad
    for x in h:
        assert A.densidad(x, "alto") > A.densidad(x, "medio") \
            > A.densidad(x, "bajo")
    # orden de magnitud a 400 km (NRLMSIS: entre 10⁻¹³ y 10⁻¹¹)
    assert 1e-13 < A.densidad(400, "medio") < 1e-11


def test_altura_escala_exponencial():
    # en una atmósfera exponencial, H = −dh/d(ln ρ) reproduce ρ
    h0, hh = 500.0, A.altura_escala(500.0, "medio")
    pred = A.densidad(h0, "medio") * math.exp(-20 / hh)
    assert pred == pytest.approx(A.densidad(h0 + 20, "medio"), rel=0.02)


def test_dadt_energia():
    """da/dt = −ρ√(μa)/B sale de dE/dt = −½ρv³·CD·A."""
    b, h = 50.0, 450.0
    rho = float(A.densidad(h))
    a = (R_T + h) * 1e3
    v = math.sqrt(MU * 1e9 / a)
    m = 1.0
    area = m / (A.CD * b)
    de = -0.5 * rho * v ** 3 * A.CD * area
    da = de * 2 * a * a / (MU * 1e9 * m)
    assert A.dadt(h, b) * 1e3 == pytest.approx(da, rel=1e-9)


def test_vida_escala_con_b():
    # da/dt ∝ 1/B: la vida es proporcional a B
    v1 = A.vida_orbital(450, 20, "medio")
    v2 = A.vida_orbital(450, 40, "medio")
    assert v2 / v1 == pytest.approx(2, rel=0.01)


def test_vida_exponencial_cerca_de_numerica():
    for k in ("bajo", "alto"):
        num = A.vida_orbital(500, 50, k)
        apr = A.vida_exponencial(500, 50, k)
        assert 0.8 < apr / num < 1.3


def test_vida_limites():
    assert A.vida_orbital(A.H_REENTRADA - 1, 50) == 0
    assert math.isinf(A.vida_orbital(900, 100, "bajo", max_anios=5))


def test_ciclo_solar():
    assert A.ciclo_solar(0) == pytest.approx(70)
    assert A.ciclo_solar(5.5) == pytest.approx(200)
    assert A.densidad_f107(500, 70) == pytest.approx(
        float(A.densidad(500, "bajo")))


def test_lab_y_cap05():
    sub = [sys.executable, "-I"]
    subprocess.run(sub + [str(REPO / "laboratorios/05_vida_orbital.py")],
                   check=True, capture_output=True)
    res = json.loads((REPO / "resultados/05_vida_orbital.json")
                     .read_text())
    for f in res["curva"]:
        assert f["alto"] <= f["ciclo_min"] <= f["ciclo_mediana"] \
            <= f["ciclo_max"] <= f["bajo"]
    r = subprocess.run(sub + [str(REPO / "calculos/cap05.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert all(isinstance(v, str) for v in d.values())
    assert d["plazo_fcc"] == "5 años"


def test_parametricos():
    a = generar("05", "estudiante-a", True)
    assert a == generar("05", "estudiante-a", True)
    assert a != generar("05", "estudiante-b", True)
    for i in range(20):
        for f in cap05.EJERCICIOS:
            enun, sol = f(rng_de(f"x{i}", "05", f.__name__))
            assert "_" not in enun and "a)" in enun and "a)" in sol


def test_kit_ia_cap05():
    err = json.loads((REPO / "ia/errores/cap05.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    assert "borrador IA" in err["autoria"]
    cap = next((REPO.parent / "capitulos").glob("05-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap
    filas = (REPO / "ia/tarjetas/cap05.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
