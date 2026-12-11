"""Pruebas del capítulo 6: el Sol, beta, eclipses, pasos y franja."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap06
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import cubesat as C
from misiones import geometria as G
from misiones import orbita as O

REPO = Path(__file__).resolve().parents[1]


def test_sol_solsticio_equinoccio_perihelio():
    _, dec, _ = G.sol(G.jd(2026, 12, 21, 20, 50))
    assert dec == pytest.approx(-23.44, abs=0.02)
    # la declinación cruza el ecuador hacia el norte entre el 19 y el 22
    # de marzo, a unos 0,4° por día
    d1 = G.sol(G.jd(2027, 3, 19))[1]
    d2 = G.sol(G.jd(2027, 3, 22))[1]
    assert d1 < 0 < d2 and d2 - d1 == pytest.approx(1.19, abs=0.05)
    _, _, d = G.sol(G.jd(2027, 1, 3))
    assert d == pytest.approx(0.9833, abs=5e-4)    # perihelio


def test_eclipse_beta_cero_es_el_del_capitulo_1():
    for h in (300, 500, 900):
        assert G.fraccion_eclipse(h, 0) == pytest.approx(C.caida_eclipse(h))


def test_eclipse_limites():
    h = 500
    bc = G.beta_critico(h)
    assert G.fraccion_eclipse(h, bc + 0.01) == 0
    assert G.fraccion_eclipse(h, -bc - 0.01) == 0
    fs = [G.fraccion_eclipse(h, b) for b in range(0, 70, 5)]
    assert all(a >= b for a, b in zip(fs, fs[1:]))     # baja con |β|


def test_eclipse_montecarlo():
    """Puntos de la órbita al azar: fracción en la sombra cilíndrica."""
    rng = np.random.default_rng(2026)
    h, r = 600.0, O.R_T + 600.0
    for beta in (0.0, 30.0, 55.0):
        b = math.radians(beta)
        s = np.array([math.cos(b), 0.0, math.sin(b)])   # Sol
        u = rng.uniform(0, 2 * math.pi, 200000)
        pos = r * np.stack([np.cos(u), np.sin(u), np.zeros_like(u)], 1)
        a = pos @ s
        perp = np.linalg.norm(pos - a[:, None] * s, axis=1)
        sombra = (a < 0) & (perp < O.R_T)
        assert sombra.mean() == pytest.approx(
            G.fraccion_eclipse(h, beta), abs=3e-3)


def test_visibilidad_coherente_con_orbita():
    for h, el in ((400, 0), (500, 10), (800, 20)):
        assert math.radians(G.angulo_central(h, el)) == pytest.approx(
            O.angulo_central_max(h, el))
        assert G.duracion_paso(h, el, 90) == pytest.approx(
            O.duracion_paso_max(h, el))
    assert G.duracion_paso(500, 10, 5) == 0
    d = [G.duracion_paso(500, 10, e) for e in (11, 20, 40, 90)]
    assert d == sorted(d)


def test_franja_tierra_plana():
    # para ángulos pequeños, franja ≈ 2·h·tan η
    assert G.franja(500, 1.0) == pytest.approx(
        2 * 500 * math.tan(math.radians(1.0)), rel=2e-3)
    with pytest.raises(ValueError):
        G.franja(500, 80)


def test_beta_sso_mediodia_equinoccio():
    """Con el nodo a las 12:00 el plano contiene al Sol en el equinoccio."""
    jd = G.jd(2027, 3, 20, 14)
    raan = G.raan_para_ltan(12.0, jd)
    i = math.degrees(O.inclinacion_heliosincrona(500))
    # raan_para_ltan usa el Sol medio: la ecuación del tiempo (unos
    # 7 min en marzo, casi 2° de ascensión recta) deja un β pequeño
    assert abs(G.angulo_beta(i, raan, jd)) < 2.5


def test_pasos_frente_a_la_teoria():
    jd0 = G.jd(2026, 12, 14)
    elem = (O.R_T + 500, 0.0, O.inclinacion_heliosincrona(500),
            math.radians(G.raan_para_ltan(10.5, jd0)), 0.0, 0.0)
    pasos = G.buscar_pasos(elem, jd0, 2, 41.389, 2.113, 0.1, 10.0)
    teo = G.duracion_paso(500, 10, 90)
    assert pasos
    assert all(p["el_max"] >= 10 for p in pasos)
    assert max(p["duracion_s"] for p in pasos) == pytest.approx(teo, rel=0.03)
    for p in pasos:   # cada paso, frente a la fórmula con su elevación
        assert p["duracion_s"] == pytest.approx(
            G.duracion_paso(500, 10, p["el_max"]), rel=0.05, abs=20)


def test_cap06_imprime_json():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap06.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert all(isinstance(v, str) for v in d.values())
    assert d["tmax_500_10"] == "7,4 min" and d["lab10_n"].isdigit()


def test_parametricos_cap06():
    a = generar("06", "estudiante-a", True)
    assert a == generar("06", "estudiante-a", True)
    assert a != generar("06", "estudiante-b", True)
    for i in range(30):
        enun, sol = cap06.eclipse_beta(rng_de(f"x{i}", "06", "eclipse_beta"))
        assert "%" in sol


def test_kit_ia_cap06():
    err = json.loads((REPO / "ia/errores/cap06.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("06-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap, f"{i} no está en la tabla del capítulo"
    filas = (REPO / "ia/tarjetas/cap06.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
