"""Pruebas del capítulo 11: equilibrio radiativo, factores de vista,
modelos de uno y de N nodos y ejercicios."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap11
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import termico as T
from misiones.orbita import R_T

REPO = Path(__file__).resolve().parents[1]


def test_cuerpo_negro_a_1_ua():
    assert T.t_cuerpo_negro_medio(1360.8) == pytest.approx(278.3, abs=0.2)
    # Tierra con albedo 0,3: unos 255 K
    t = (T.olr_balance(1360.8, 0.3) / T.SIGMA) ** 0.25
    assert t == pytest.approx(254.6, abs=0.5)


def test_factor_vista_nadir_y_limites():
    for h in (300.0, 500.0, 2000.0):
        assert T.f_placa_tierra(h, 0) == pytest.approx(
            (R_T / (R_T + h)) ** 2, rel=1e-4)
        assert T.f_placa_tierra(h, 180) == 0.0
    # la suma de una placa y su opuesta es la de una esfera·2
    for psi in (30, 60, 90):
        f = T.f_placa_tierra(500, psi) + T.f_placa_tierra(500, 180 - psi)
        assert 0 < f <= 1


def test_factor_vista_medio_es_el_de_la_esfera():
    """Promedio sobre orientaciones al azar = (1 − cos ρ)/2."""
    psi = np.linspace(0, 180, 361)
    w = np.sin(np.radians(psi))
    f = np.array([T.f_placa_tierra(500, p, 80) for p in psi])
    assert (f * w).sum() / w.sum() == pytest.approx(
        T.f_medio_tierra(500), rel=2e-3)


def test_un_nodo_converge_al_equilibrio():
    """Sin eclipse (β alto) y sin albedo variable, el transitorio llega
    a la temperatura de equilibrio de las cargas medias."""
    m = T.UnNodo(0.06, 1.0, 900.0, 0.5, 0.8, q_int_w=1.0, beta_deg=89.0,
                 caso="frio")
    ts, temp = m.simular(10, dt=20.0)
    q = m.cargas(math.pi / 2)
    assert temp[-1] == pytest.approx(T.t_equilibrio(q, 0.8, 0.06),
                                     abs=0.3)


def test_nodal_conserva_energia():
    """Dos nodos aislados del exterior, sin cargas: la energía total no
    cambia y tienden a la misma temperatura."""
    a = T.Nodo("a", 100.0)
    b = T.Nodo("b", 300.0)
    m = T.ModeloNodal([a, b], {("a", "b"): 0.5}, {("a", "b"): 1e-9})
    m.nodos[0].q_int = 0.0
    ts, out, _ = m.simular(1, dt=10.0, t0_c=20.0)
    assert out[-1, 0] == pytest.approx(out[-1, 1], abs=1e-6)
    t0 = np.array([50.0, 10.0]) + T.K0
    d = m.derivada(t0, 0.0, False)
    assert 100.0 * d[0] + 300.0 * d[1] == pytest.approx(0, abs=1e-9)


def test_lab_resultados_coherentes():
    L = json.loads((REPO / "resultados/11_modelo_termico.json").read_text())
    n = L["n_nodos"]
    bat = n["frio"]["nodos"].index("bateria")
    assert n["frio"]["min"][bat] > n["frio_sin_cal"]["min"][bat]
    assert n["caliente"]["cal_frac"] == 0
    assert 0 < n["frio"]["cal_frac"] < 1


def test_cap11_imprime_json():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap11.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["caliente_S"] == "1 414 W/m²"
    assert all(isinstance(v, str) for v in d.values())


def test_parametricos_11():
    a = generar("11", "estudiante-a", True)
    assert a == generar("11", "estudiante-a", True)
    assert a != generar("11", "estudiante-b", True)
    for i in range(20):
        enun, sol = cap11.vista(rng_de(f"v{i}", "11", "vista"))
        assert "°" in sol


def test_kit_ia_cap11():
    err = json.loads((REPO / "ia/errores/cap11.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("11-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap, f"{i} no está en la tabla del capítulo"
    filas = (REPO / "ia/tarjetas/cap11.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
