"""Pruebas del capítulo 9: material, frecuencias propias, quemador y
ejercicios."""
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from ejercicios import cap09
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import estructura as E

REPO = Path(__file__).resolve().parents[1]


def test_al6061_nist_razonable():
    m = E.AL6061
    assert 68e9 < m.E < 72e9
    assert 150 < m.k < 160
    assert 880 < m.cp < 960
    assert 21e-6 < m.alfa < 24e-6
    # el aluminio se vuelve más rígido al enfriarse
    assert E.al6061_E(100) > E.al6061_E(293)


def test_voladizo_fem_converge_desde_arriba():
    l, ei, m = 0.3, 2.0, 0.4
    exacta = E.f_voladizo(l, ei, m)
    fs = [E.fem_voladizo(l, ei, m, n)[0] for n in (1, 2, 4, 8)]
    assert all(f >= exacta * (1 - 1e-9) for f in fs)
    assert all(a >= b for a, b in zip(fs, fs[1:]))
    assert fs[-1] == pytest.approx(exacta, rel=1e-5)
    # modo 2 con 16 elementos
    f2 = E.fem_voladizo(l, ei, m, 16)[1]
    assert f2 == pytest.approx(E.f_voladizo(l, ei, m, 2), rel=1e-4)


def test_bisagra_casos_limite():
    l, ei, m = 0.3, 2.0, 0.4
    rigida = E.fem_voladizo(l, ei, m, 16, k_bisagra=1e9)[0]
    assert rigida == pytest.approx(E.f_voladizo(l, ei, m), rel=1e-4)
    # muelle de giro muy blando: sólido rígido que pivota, ω² = 3k/(mL³)
    k = 1e-3
    blanda = E.fem_voladizo(l, ei, m, 16, k_bisagra=k)[0]
    assert blanda == pytest.approx(
        math.sqrt(3 * k / (m * l ** 3)) / (2 * math.pi), rel=1e-3)


def test_placa_diferencias_finitas_converge():
    a, b, h = 0.2, 0.1, 1.5e-3
    exacta = E.f_placa_apoyada(a, b, h)
    e1 = abs(E.fd_placa_apoyada(a, b, h, nx=10, ny=5) / exacta - 1)
    e2 = abs(E.fd_placa_apoyada(a, b, h, nx=20, ny=10) / exacta - 1)
    assert e2 < e1 / 3          # orden 2: el error baja ~4 veces
    # f ∝ h y una placa cuadrada: modo (1,2) = 2,5 veces el (1,1)
    assert E.f_placa_apoyada(a, b, 2 * h) == pytest.approx(2 * exacta)
    q11 = E.f_placa_apoyada(0.1, 0.1, h)
    assert E.f_placa_apoyada(0.1, 0.1, h, m=1, n=2) == pytest.approx(
        2.5 * q11)


def test_quemador():
    dtf, tau, t = E.quemador(1.0, 0.02, 0.004, 172)
    assert dtf == pytest.approx(250) and tau == pytest.approx(5)
    assert 5 < t < 7
    assert math.isinf(E.quemador(0.5, 0.02, 0.004, 172)[2])
    # pérdidas pequeñas: tiende al caso adiabático C·ΔT/P
    t_ad = E.quemador(1.0, 0.02, 1e-7, 172)[2]
    assert t_ad == pytest.approx(0.02 * 172 / 1.0, rel=1e-3)


def test_cap09_imprime_json():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap09.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["rail_ancho"] == "8,5 mm"
    assert all(isinstance(v, str) for v in d.values())


def test_parametricos_09():
    a = generar("09", "estudiante-a", True)
    assert a == generar("09", "estudiante-a", True)
    assert a != generar("09", "estudiante-b", True)
    for i in range(30):
        enun, sol = cap09.voladizo(rng_de(f"v{i}", "09", "voladizo"))
        assert "Hz" in sol
        enun, sol = cap09.margen(rng_de(f"m{i}", "09", "margen"))
        assert "MS" in sol


def test_kit_ia_cap09():
    err = json.loads((REPO / "ia/errores/cap09.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("09-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap, f"{i} no está en la tabla del capítulo"
    filas = (REPO / "ia/tarjetas/cap09.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
