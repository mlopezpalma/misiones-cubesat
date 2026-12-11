"""Pruebas del capítulo 22: camino crítico, Monte Carlo, valor ganado,
FMECA, riesgos y ejercicios."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios.generar import generar
from misiones import proyecto as PR

REPO = Path(__file__).resolve().parents[1]
TAR = {"A": [], "B": ["A"], "C": ["A"], "D": ["B", "C"]}


def test_cpm():
    fin, ini, hol = PR.cpm(TAR, {"A": 4, "B": 10, "C": 7, "D": 3})
    assert fin == 17
    assert ini["D"] == 14
    assert hol == {"A": 0, "B": 0, "C": 3, "D": 0}


def test_montecarlo_sin_incertidumbre_es_cpm():
    est = {"A": (4, 4, 4), "B": (10, 10, 10), "C": (7, 7, 7),
           "D": (3, 3, 3)}
    tot, ic = PR.montecarlo(TAR, est, 100, np.random.default_rng(0))
    assert np.allclose(tot, 17)
    assert ic["B"] == 1 and ic["C"] == 0


def test_sesgo_de_fusion():
    """Dos ramas paralelas iguales: E[máx] > máx de las medias."""
    tar = {"A": [], "B": [], "C": ["A", "B"]}
    est = {"A": (5, 10, 15), "B": (5, 10, 15), "C": (1, 1, 1)}
    tot, ic = PR.montecarlo(tar, est, 40000, np.random.default_rng(1))
    assert tot.mean() > 11 + 0.5
    assert ic["A"] == pytest.approx(0.5, abs=0.02)


def test_valor_ganado():
    v = PR.valor_ganado(100, 80, 100, 1000)
    assert v["spi"] == pytest.approx(0.8)
    assert v["cpi"] == pytest.approx(0.8)
    assert v["eac"] == pytest.approx(1250)


def test_fmeca_ecss():
    assert PR.criticidad("catastrófica", 1e-9) == (4, True)
    assert PR.criticidad("crítica", 0.01) == (9, True)
    assert PR.criticidad("mayor", 0.002) == (6, True)
    assert PR.criticidad("mayor", 1e-4) == (4, False)
    assert PR.numero_probabilidad(0.2) == 4


def test_riesgos_y_equipo():
    assert PR.nivel_riesgo(PR.exposicion(5, 3)) == "alto"
    assert PR.nivel_riesgo(4) == "bajo"
    assert PR.permanencia(0.5, 2) == pytest.approx(0.25)


def test_cap22_imprime_json():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap22.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["fm_antena_cn"] == "9"
    assert all(isinstance(v, str) for v in d.values())


def test_parametricos_22():
    a = generar("22", "estudiante-a", True)
    assert a == generar("22", "estudiante-a", True)
    assert a != generar("22", "estudiante-b", True)


def test_kit_ia_cap22():
    err = json.loads((REPO / "ia/errores/cap22.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("22-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap, f"{i} no está en la tabla del capítulo"
    filas = (REPO / "ia/tarjetas/cap22.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
