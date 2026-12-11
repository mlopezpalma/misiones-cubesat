"""Pruebas del capítulo 23: márgenes, enlace, energía, el cuaderno de
presupuestos y ejercicios."""
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from ejercicios.generar import generar
from misiones import presupuestos as PR

REPO = Path(__file__).resolve().parents[1]


def test_margenes_de_madurez():
    nom, mad = PR.con_madurez([("a", 1.0, "existente"),
                               ("b", 1.0, "cambios menores"),
                               ("c", 1.0, "nuevo")])
    assert nom == 3.0 and mad == pytest.approx(3.35)
    assert PR.margen_disponible(6.0, 5.0) == pytest.approx(0.2)
    assert PR.semaforo(0.25, 0.2) == "cumple"
    assert PR.semaforo(0.1, 0.2) == "justo"
    assert PR.semaforo(-0.1, 0.2) == "no cumple"


def test_perdida_espacio_libre():
    # a 1 km y 300 MHz (λ ≈ 1 m): 20·log₁₀(4π·1000) ≈ 82 dB
    assert PR.perdida_espacio_libre(1.0, 299792458.0) == pytest.approx(
        20 * math.log10(4 * math.pi * 1000), rel=1e-9)
    # doble distancia: +6,02 dB
    d = (PR.perdida_espacio_libre(2000, 437e6)
         - PR.perdida_espacio_libre(1000, 437e6))
    assert d == pytest.approx(20 * math.log10(2))


def test_enlace_doble_potencia_doble_tasa():
    """Doblar la potencia y la tasa deja igual la Eb/N0."""
    a = PR.enlace(1, 0, 12, 1695, 437e6, 500, 9600, 6, 10)
    b = PR.enlace(2, 0, 12, 1695, 437e6, 500, 19200, 6, 10)
    assert a["eb_n0_db"] == pytest.approx(b["eb_n0_db"])


def test_estado_de_carga():
    t, soc = PR.estado_carga(10.0, 2.0, 5400, 0.35, 20.0, orbitas=3)
    assert max(soc) <= 1.0 and min(soc) > 0.8
    dod = PR.profundidad_descarga(2.0, 0.35 * 5400, 20.0)
    assert 1 - min(soc) == pytest.approx(dod, rel=0.02)


def test_cuaderno_de_presupuestos():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "laboratorios/23_presupuestos.py")],
                       capture_output=True, text=True, check=True)
    assert "datos" in r.stdout
    L = json.loads((REPO / "resultados/23_presupuestos.json").read_text())
    assert L["masa"]["veredicto"] == "cumple"
    assert L["datos"]["veredicto"] == "no cumple"
    assert L["vida"]["anios"]["bajo"] > L["vida"]["anios"]["alto"]


def test_cap23_imprime_json():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap23.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["esa_sistema"] == "20 %"
    assert all(isinstance(v, str) for v in d.values())


def test_parametricos_23():
    a = generar("23", "estudiante-a", True)
    assert a == generar("23", "estudiante-a", True)
    assert a != generar("23", "estudiante-b", True)


def test_kit_ia_cap23():
    err = json.loads((REPO / "ia/errores/cap23.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("23-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap, f"{i} no está en la tabla del capítulo"
    filas = (REPO / "ia/tarjetas/cap23.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
