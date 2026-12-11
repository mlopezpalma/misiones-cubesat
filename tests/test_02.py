"""Pruebas del capítulo 2: revisión de requisitos, presupuestos,
Monte Carlo y ejercicios paramétricos."""
import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap02
from ejercicios.comun import rng_de
from ejercicios.generar import generar

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "lab02", REPO / "laboratorios/02_requisitos.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)


def req(texto, metodo="T", padre="M-1", nivel="sistema"):
    return {"id": "X", "padre": padre, "nivel": nivel, "texto": texto,
            "metodo": metodo}


def test_requisito_bueno_sin_defectos():
    r = req("La batería deberá mantener 0 °C o más en eclipse.")
    assert L.defectos(r, {"M-1"}) == []


@pytest.mark.parametrize("texto, clave", [
    ("El satélite deberá ser lo más ligero posible.", "vago"),
    ("El ADCS deberá funcionar correctamente con 1 rueda.", "vago"),
    ("La radio deberá emitir a 1 W y deberá recibir a 9600 bit/s.",
     "compuesto"),
    ("La antena se despliega en 30 min.", "deberá"),
    ("El software deberá registrar las anomalías.", "cifra"),
])
def test_defectos_de_redaccion(texto, clave):
    d = " ".join(L.defectos(req(texto), {"M-1"}))
    assert clave in d


def test_trazabilidad_y_metodo():
    assert "huérfano" in " ".join(L.defectos(req("deberá 1", padre=""),
                                             set()))
    assert "inexistente" in " ".join(L.defectos(req("deberá 1"), set()))
    assert "método" in " ".join(L.defectos(req("deberá 1", metodo=""),
                                           {"M-1"}))
    # los requisitos de misión no necesitan padre
    assert L.defectos(req("deberá 1", padre="", nivel="mision"),
                      set()) == []


def test_margen_gsfc():
    p = {"masa_admisible_g": 2000, "mga_por_madurez": {"medido": 0.0},
         "masa": [["a", 1500, "medido"]]}
    m = L.masa(p)
    assert m["margen"] == pytest.approx(500 / 1500)


def test_triangular_inversa():
    u = np.random.default_rng(1).random(200000)
    x = L.triangular_inv(u, -1.0, 0.5, 2.0)
    assert x.min() >= -1 and x.max() <= 2
    assert x.mean() == pytest.approx((-1 + 0.5 + 2) / 3, abs=0.01)


def test_montecarlo_independiente_frente_a_correlado():
    p = json.loads((REPO / "datos/02_presupuestos_ejemplo.json")
                   .read_text())
    _, ind = L.montecarlo(p)
    _, cor = L.montecarlo(p, correlado=True)
    # misma media, más dispersión si los crecimientos van juntos
    assert ind["media_g"] == pytest.approx(cor["media_g"], rel=0.01)
    assert cor["sigma_g"] > 1.5 * ind["sigma_g"]
    assert cor["p_exceso"] > ind["p_exceso"]


def test_datos_y_potencia_coherentes():
    p = json.loads((REPO / "datos/02_presupuestos_ejemplo.json")
                   .read_text())
    d = L.datos(p)
    assert d["capacidad_mb"] == pytest.approx(4 * 6 * 60 * 1e6 * 0.8
                                              / 8e6)
    w = L.potencia(p)
    assert 0 < w["margen"] < 1


def test_cap02_imprime_json():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap02.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["e1_margen"] == "19,7 %"
    assert all(isinstance(v, str) for v in d.values())


def test_parametricos():
    a = generar("02", "estudiante-a", True)
    assert a == generar("02", "estudiante-a", True)
    assert a != generar("02", "estudiante-b", True)
    for i in range(30):
        enun, sol = cap02.incertidumbre(rng_de(f"x{i}", "02", "i"))
        n = int(enun.split(" tiene ")[1].split(" elementos")[0])
        assert n >= 4 and "√n·σ" in sol
    assert math.isfinite(1.0)


def test_kit_ia_cap02():
    err = json.loads((REPO / "ia/errores/cap02.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("02-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap
    filas = (REPO / "ia/tarjetas/cap02.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
