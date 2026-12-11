"""Pruebas del capítulo 4: física de misiones.orbita, ejercicios y kit."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap04
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import orbita as O

REPO = Path(__file__).resolve().parents[1]


def test_constantes():
    assert O.J2 == pytest.approx(1.08263e-3, rel=1e-5)
    assert O.grados_por_dia(O.OMEGA_SOL) == pytest.approx(0.9856, 1e-4)


def test_tercera_ley_y_geoestacionaria():
    a_geo = O.semieje_de_periodo(2 * math.pi / O.OMEGA_T)
    assert a_geo == pytest.approx(42164, abs=1)
    assert O.periodo(O.R_T + 500) / 60 == pytest.approx(94.6, abs=0.1)
    # vis-viva en órbita circular = velocidad circular
    assert O.vis_viva(7000, 7000) == pytest.approx(
        O.velocidad_circular(7000))


@pytest.mark.parametrize("e", [0.0, 0.01, 0.3, 0.7, 0.95])
def test_kepler(e):
    for m in np.linspace(0, 2 * math.pi, 37):
        ex = O.resolver_kepler(m, e)
        assert ex - e * math.sin(ex) == pytest.approx(
            math.fmod(m, 2 * math.pi), abs=1e-10)
        nu = O.verdadera_de_excentrica(ex, e)
        assert O.media_de_verdadera(nu, e) % (2 * math.pi) == \
            pytest.approx(math.fmod(m, 2 * math.pi) % (2 * math.pi),
                          abs=1e-9)


def test_ida_y_vuelta_elementos():
    el = (7200.0, 0.05, 1.2, 0.4, 2.1, 0.7)
    r, v = O.elementos_a_estado(*el)
    assert np.allclose(O.estado_a_elementos(r, v), el, atol=1e-9)
    # energía y momento angular
    eps = v @ v / 2 - O.MU / np.linalg.norm(r)
    assert eps == pytest.approx(-O.MU / (2 * el[0]))


def test_kepler_conserva_energia():
    el = (7000.0, 0.1, 0.9, 0.0, 0.0, 0.0)
    for t in (0, 1000, 5000, 20000):
        r, v = O.propagar_kepler(el, t)
        eps = v @ v / 2 - O.MU / np.linalg.norm(r)
        assert eps == pytest.approx(-O.MU / 14000, rel=1e-10)


def test_j2_signos_y_limites():
    a = O.R_T + 500
    assert O.tasas_j2(a, 0, 0.3)[0] < 0            # prógrada: regresa
    assert O.tasas_j2(a, 0, 2.5)[0] > 0            # retrógrada: avanza
    assert O.tasas_j2(a, 0, math.pi / 2)[0] == pytest.approx(0,
                                                             abs=1e-20)
    ic = math.asin(math.sqrt(0.8))                  # inclinación crítica
    assert O.tasas_j2(a, 0.01, ic)[1] == pytest.approx(0, abs=1e-15)
    # ISS: unos −5 °/día
    d = O.grados_por_dia(O.tasas_j2(O.R_T + 420, 0,
                                    math.radians(51.6))[0])
    assert -5.1 < d < -4.8


def test_heliosincrona():
    for h in (400, 600, 800):
        i = O.inclinacion_heliosincrona(h)
        assert 96 < math.degrees(i) < 99.5
        d = O.tasas_j2(O.R_T + h, 0, i)[0]
        assert d == pytest.approx(O.OMEGA_SOL, rel=1e-9)


def test_j2_integrado_frente_a_secular():
    """Integrar la fuerza de J₂ un día (RK4, paso de 10 s) da la
    deriva secular del nodo."""

    def f(y):
        r, v = y[:3], y[3:]
        x, yy, z = r
        rn = np.linalg.norm(r)
        k = 1.5 * O.J2 * O.MU * O.R_T ** 2 / rn ** 5
        zz = 5 * z * z / rn ** 2
        acc = -O.MU * r / rn ** 3 + k * np.array(
            [x * (zz - 1), yy * (zz - 1), z * (zz - 3)])
        return np.r_[v, acc]
    a, i = O.R_T + 500, math.radians(51.6)
    r0, v0 = O.elementos_a_estado(a, 0.0, i, 0.0, 0.0, 0.0)
    t, h = O.DIA_S, 10.0
    y = np.r_[r0, v0]
    for _ in range(int(t / h)):
        k1 = f(y)
        k2 = f(y + h / 2 * k1)
        k3 = f(y + h / 2 * k2)
        k4 = f(y + h * k3)
        y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    raan = O.estado_a_elementos(y[:3], y[3:])[3]
    raan = (raan + math.pi) % (2 * math.pi) - math.pi
    secular = O.tasas_j2(a, 0, i)[0] * t
    # los términos periódicos de J₂ hacen que no coincida exactamente
    assert raan == pytest.approx(secular, rel=0.03)


def test_visibilidad():
    lat, lon = 41.39, 2.11
    sobre = O.geodesicas_a_ecef(lat, lon, 500)
    el, _, rho = O.ver_desde(sobre, lat, lon)
    assert el == pytest.approx(90, abs=1e-6)
    assert rho == pytest.approx(500, abs=1e-6)
    assert O.distancia_oblicua(500, 90) == pytest.approx(500)
    # horizonte: √((R+h)² − R²)
    assert O.distancia_oblicua(500, 0) == pytest.approx(
        math.sqrt((O.R_T + 500) ** 2 - O.R_T ** 2))
    assert O.angulo_central_max(500, 10) < O.angulo_central_max(500, 0)
    assert 0 < O.fraccion_area_visible(500) < 0.5
    la, lo, h = O.ecef_a_geodesicas(sobre)
    assert (la, lo, h) == pytest.approx((lat, lon, 500), abs=1e-6)


def test_gmst_j2000():
    # GMST en J2000.0 (UT1): 280,46061837°
    assert math.degrees(O.gmst(2451545.0)) == pytest.approx(
        280.46061837, abs=1e-6)
    assert O.fecha_juliana(2000, 1, 1, 12) == 2451545.0


def test_cap04_imprime_json():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap04.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["t500"] == "94,6 min"
    assert all(isinstance(v, str) for v in d.values())


def test_resultados_lab():
    L = json.loads((REPO / "resultados/04_propagar_iss.json")
                   .read_text())
    s = {round(f["dias"]): f for f in L["serie"]
         if abs(f["dias"] - round(f["dias"])) < 0.01}
    # SGP4 mejor que Kepler+J2, y este mejor que Kepler, a 3 días
    assert s[3]["SGP4"] < s[3]["Kepler+J2"] < s[3]["Kepler"]
    assert L["deriva_nodo_oem_deg_dia"] == pytest.approx(
        L["deriva_nodo_j2_deg_dia"], rel=0.02)


def test_lab_con_sgp4():
    pytest.importorskip("sgp4")
    pytest.importorskip("skyfield")
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "lab04", REPO / "laboratorios/04_propagar_iss.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    omm = {"EPOCH": "2026-12-09T21:44:06.443232", "MEAN_MOTION": 15.5,
           "ECCENTRICITY": 0.0007, "INCLINATION": 51.63,
           "RA_OF_ASC_NODE": 150.0, "ARG_OF_PERICENTER": 113.0,
           "MEAN_ANOMALY": 247.0}
    a = m.elementos_omm(omm)[0]
    assert a == pytest.approx(O.semieje_de_periodo(86400 / 15.5))


def test_parametricos():
    a = generar("04", "estudiante-a", True)
    assert a == generar("04", "estudiante-a", True)
    assert a != generar("04", "estudiante-b", True)
    for i in range(30):
        enun, sol = cap04.heliosincrona(rng_de(f"x{i}", "04", "h"))
        assert "i = 9" in sol


def test_kit_ia_cap04():
    err = json.loads((REPO / "ia/errores/cap04.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("04-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap
    filas = (REPO / "ia/tarjetas/cap04.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
