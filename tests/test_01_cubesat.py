"""Pruebas del capítulo 1: formatos, física y ejercicios."""
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from ejercicios import cap01
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import cubesat as C

REPO = Path(__file__).resolve().parents[1]


def test_formatos_cds():
    # tabla 1 de la CDS Rev. 14.1
    masas = {k: f.masa_max_kg for k, f in C.FORMATOS.items()}
    assert masas == {"1U": 2.0, "1.5U": 3.0, "2U": 4.0, "3U": 6.0,
                     "6U": 12.0, "12U": 24.0}
    # 1U, 2U y 3U tienen la misma densidad máxima: masa ∝ longitud
    rho = [C.FORMATOS[k].densidad_max for k in ("1U", "2U", "3U")]
    assert max(rho) - min(rho) < 0.01


def test_cauchy_montecarlo():
    """El área proyectada media de un prisma que gira al azar es S/4."""
    import numpy as np
    f = C.FORMATOS["3U"]
    a, b, c = (x / 1e3 for x in (f.x_mm, f.y_mm, f.z_mm))
    rng = np.random.default_rng(0)
    u = rng.normal(size=(200000, 3))
    u /= np.linalg.norm(u, axis=1)[:, None]
    proy = (b * c * abs(u[:, 0]) + a * c * abs(u[:, 1])
            + a * b * abs(u[:, 2]))
    assert proy.mean() == pytest.approx(f.superficie_m2 / 4, rel=5e-3)


def test_celula_coherente():
    """η·S·A y Vmp·Imp de la hoja de datos coinciden (< 1 %)."""
    p_eta = C.potencia_celula(C.S_HOJA)
    assert C.CELULA_VMP * C.CELULA_IMP == pytest.approx(p_eta, rel=0.01)
    assert C.potencia_celula(theta_deg=90) == pytest.approx(0, abs=1e-12)
    assert C.potencia_celula(theta_deg=120) == 0


def test_eclipse_limites():
    assert C.caida_eclipse(0) == pytest.approx(0.5)
    assert C.caida_eclipse(1e7) < 0.01
    assert 0.37 < C.caida_eclipse(500) < 0.39


def test_celulas_en_cara():
    assert C.celulas_en_cara(100, 113.5) == 2
    assert C.celulas_en_cara(50, 50) == 0


def test_cap01_imprime_json():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap01.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["1U_masa"] == "2,00 kg"
    assert all(isinstance(v, str) for v in d.values())
    assert not any("." in v and v[0].isdigit() and "," not in v
                   and "U" not in v for v in d.values())


def test_parametricos_reproducibles_y_distintos():
    a = generar("01", "estudiante-a", True)
    assert a == generar("01", "estudiante-a", True)
    assert a != generar("01", "estudiante-b", True)
    assert "*Solución.*" not in generar("01", "estudiante-a")


def test_parametrico_intervalo_correcto():
    for i in range(50):
        enun, sol = cap01.intervalo(rng_de(f"x{i}", "01", "intervalo"))
        assert "de " in sol and "%" in sol


def test_parametrico_eclipse_coherente():
    enun, sol = cap01.eclipse(rng_de("y", "01", "eclipse"))
    h = float(enun.split("circular de ")[1].split(" km")[0])
    fe = math.asin(6378.137 / (6378.137 + h)) / math.pi
    assert f"{100 * fe:.1f}".replace(".", ",") in sol


def test_kit_ia_cap01():
    err = json.loads((REPO / "ia/errores/cap01.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("01-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap, f"{i} no está en la tabla del capítulo"
    filas = (REPO / "ia/tarjetas/cap01.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
