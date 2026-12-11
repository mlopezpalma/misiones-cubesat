"""Pruebas del capítulo 3: reglas del laboratorio, huella, calendario
y ejercicios paramétricos."""
import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from ejercicios import cap03
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import orbita as O

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "lab03", REPO / "laboratorios/03_decision_regulatoria.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

BASE = {"id": "X", "satelites": 1, "masa_kg": 4.0, "anios_operacion": 2,
        "lucro": False, "datos_venta": False, "cifrado": "ninguno",
        "vida_tras_fin_anios": 3, "lanzamiento_fuera_ue": False}


def caso(**k):
    c = dict(BASE)
    c.update(k)
    return c


def test_aficionado():
    assert L.aficionado(caso())[0] == "sí"
    assert L.aficionado(caso(cifrado="telecomando"))[0] == "sí"
    assert L.aficionado(caso(cifrado="datos"))[0] == "no"
    assert L.aficionado(caso(datos_venta=True))[0] == "no"
    assert L.aficionado(caso(finalidad="investigacion"))[0] == "dudoso"


@pytest.mark.parametrize("k, v, ok", [
    ("anios_operacion", 3, True), ("anios_operacion", 3.5, False),
    ("satelites", 10, True), ("satelites", 11, False),
    ("masa_kg", 100, True), ("masa_kg", 120, False)])
def test_resolucion32_limites(k, v, ok):
    assert (L.resolucion32(caso(**{k: v}))[0] == "sí") is ok


def test_reentrada():
    assert L.reentrada(caso(vida_tras_fin_anios=5)) == {
        "IADC": True, "FCC y ESA": True}
    assert L.reentrada(caso(vida_tras_fin_anios=26)) == {
        "IADC": False, "FCC y ESA": False}


def test_huella_fisica():
    # la huella crece con la altitud y se encoge con la elevación mínima
    assert O.angulo_central_max(600) > O.angulo_central_max(400)
    assert O.angulo_central_max(500, 10) < O.angulo_central_max(500, 0)
    # en el límite h → ∞ se ve media Tierra
    assert O.fraccion_area_visible(1e9) == pytest.approx(0.5, abs=1e-5)
    # cos λ = R/(R + h) con elevación 0
    assert math.cos(O.angulo_central_max(500)) == pytest.approx(
        O.R_T / (O.R_T + 500))


def test_cap03_imprime_json():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap03.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["r32_anios"] == "3" and d["iadc_anios"] == "25"
    assert d["cal_notif"] == "15 de mayo de 2028"
    assert all(isinstance(v, str) for v in d.values())


def test_parametricos():
    a = generar("03", "estudiante-a", True)
    assert a == generar("03", "estudiante-a", True)
    assert a != generar("03", "estudiante-b", True)
    for i in range(40):
        enun, sol = cap03.resolucion32(rng_de(f"x{i}", "03", "r"))
        n = int(enun.split("tiene ")[1].split(" satélites")[0])
        assert (n > 10) <= ("10 satélites" in sol)


def test_kit_ia_cap03():
    err = json.loads((REPO / "ia/errores/cap03.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("03-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap
    filas = (REPO / "ia/tarjetas/cap03.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
