"""Pruebas del capítulo 7: oxígeno atómico, ciclos, Poisson, dosis y
ejercicios."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap07
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import entorno as E

REPO = Path(__file__).resolve().parents[1]


def test_oxigeno_y_erosion():
    # más O abajo y con el Sol activo
    assert E.flujo_oxigeno(300) > E.flujo_oxigeno(500)
    assert E.flujo_oxigeno(400, "alto") > E.flujo_oxigeno(400, "bajo")
    # erosión lineal en la fluencia: 10²⁰ átomos/cm² → 3 µm
    assert E.erosion_um(1e24) == pytest.approx(3.0)


def test_ciclos():
    n = E.ciclos_termicos(500)
    assert 5000 < n < 6000
    assert E.ciclos_termicos(500, 2) == pytest.approx(2 * n)


def test_poisson_garwood():
    # valores conocidos: k = 0 → 3,689/t; k = 4 → [1,090; 10,242]
    _, lo, hi = E.poisson_garwood(0, 1.0)
    assert lo == 0 and hi == pytest.approx(3.689, abs=1e-3)
    _, lo, hi = E.poisson_garwood(4, 1.0)
    assert lo == pytest.approx(1.090, abs=1e-3)
    assert hi == pytest.approx(10.242, abs=1e-3)


def test_poisson_cobertura():
    rng = np.random.default_rng(7)
    lam = 5.0
    k = rng.poisson(lam, 3000)
    dentro = [E.poisson_garwood(int(x), 1)[1] <= lam
              <= E.poisson_garwood(int(x), 1)[2] for x in k]
    assert np.mean(dentro) >= 0.95


def test_dosis_y_espesor():
    t = [0.5, 1, 2, 4]
    d = [1000.0, 300.0, 100.0, 50.0]
    assert E.dosis_interp(t, d, 1.0) == pytest.approx(300)
    assert 300 > E.dosis_interp(t, d, 1.5) > 100
    tm = E.espesor_minimo(t, d, 1.0, 400.0, rdm=2.0)
    assert 1.3 < tm < 1.45   # 300·3⁻ˣ = 200 → 1,37 mm
    assert E.espesor_minimo(t, d, 1.0, 10.0) is None


def test_masa_caja():
    m = E.masa_caja_al(100, 100, 100, 1.0)
    # ≈ superficie·espesor·densidad para paredes finas
    assert m == pytest.approx(6 * 0.01 * 1e-3 * 2700, rel=0.03)


def test_lab_y_cap07():
    sub = [sys.executable, "-I"]
    subprocess.run(sub + [str(REPO / "laboratorios/07_dosis.py")],
                   check=True, capture_output=True)
    res = json.loads((REPO / "resultados/07_dosis.json").read_text())
    assert res["sintetico"] is True
    d = [res["dosis_mision_rad"][k] for k in ("0.5", "1", "2", "5")]
    assert all(a > b for a, b in zip(d, d[1:]))
    r = subprocess.run(sub + [str(REPO / "calculos/cap07.py")],
                       capture_output=True, text=True, check=True)
    assert json.loads(r.stdout)["tml"] == "1,0 %"


def test_parametricos():
    a = generar("07", "estudiante-a", True)
    assert a == generar("07", "estudiante-a", True)
    assert a != generar("07", "estudiante-b", True)
    for i in range(20):
        for f in cap07.EJERCICIOS:
            enun, sol = f(rng_de(f"x{i}", "07", f.__name__))
            assert "_" not in enun and "a)" in sol


def test_kit_ia_cap07():
    err = json.loads((REPO / "ia/errores/cap07.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    assert "borrador IA" in err["autoria"]
    cap = next((REPO.parent / "capitulos").glob("07-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap
    filas = (REPO / "ia/tarjetas/cap07.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
