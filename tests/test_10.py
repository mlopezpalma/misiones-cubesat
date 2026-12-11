"""Pruebas del capítulo 10: célula, modelo de un diodo, MPPT,
batería, eclipses, balance y ejercicios."""
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from ejercicios import cap10
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import energia as P
from misiones.geometria import fraccion_eclipse

REPO = Path(__file__).resolve().parents[1]


def test_hoja_coherente():
    """η·S·A y Vmp·Imp de la hoja coinciden (< 0,5 %) en todas las
    fluencias, y la potencia baja con la fluencia."""
    ps = []
    for voc, isc, vmp, imp, eta in P.CIC_6X12.values():
        p = vmp * imp / 1e6
        assert p == pytest.approx(eta / 100 * P.S_HOJA
                                  * P.AREA_CELULA_M2, rel=5e-3)
        assert voc > vmp and isc > imp
        ps.append(p)
    assert all(a > b for a, b in zip(ps, ps[1:]))


def test_diodo_pasa_por_la_hoja():
    for t in (-20.0, 28.0, 60.0, 90.0):
        c = P.celula(t)
        d = P.ajustar_diodo(c)
        assert d.voc() == pytest.approx(c.voc, rel=1e-6)
        assert float(d.corriente(0.0)[0]) == pytest.approx(c.isc, rel=1e-3)
        vm, im, pm = d.mpp(n=20000)
        assert vm == pytest.approx(c.vmp, abs=2e-3)
        assert pm == pytest.approx(c.pmp, rel=1e-4)
        assert d.rs > 0


def test_diodo_irradiancia():
    """Con la mitad de luz: corriente mitad y Voc baja a·ln 2."""
    d = P.ajustar_diodo(P.celula())
    assert float(d.corriente(0.0, 0.5)[0]) == pytest.approx(
        0.5 * d.iph, rel=1e-3)
    assert d.voc(1) - d.voc(0.5) == pytest.approx(d.a * math.log(2),
                                                  rel=1e-3)


def test_det_nunca_supera_mpp():
    d = P.ajustar_diodo(P.celula(60.0))
    pm = d.mpp()[2]
    for v in (6.0, 6.5, 7.0, 7.5, 8.0, 9.0):
        assert P.potencia_directa(d, 3, v) <= 3 * pm * (1 + 1e-6)
    assert P.potencia_directa(d, 3, 9.0) == 0.0


def test_eclipse_simulado_igual_a_formula():
    """La fracción de pasos en sombra del simulador coincide con la
    fórmula de la sombra cilíndrica."""
    import numpy as np
    for beta in (0.0, 40.0, 70.0):
        u = np.linspace(0, 2 * math.pi, 20000, endpoint=False)
        f = P.en_sombra(u, 500.0, beta).mean()
        assert f == pytest.approx(fraccion_eclipse(500.0, beta), abs=1e-3)


def test_simulador_conserva_energia():
    """Con consumo nulo y batería llena, no cambia; con generación
    nula, la energía baja lo que pide la carga/η."""
    mis = P.Mision(p_luz_w=0.0, soc0=1.0)
    t, soc, car, gen = P.simular(mis, lambda k, u, s: 2.0, n_orbitas=1)
    e_bat = mis.bateria.energia_wh
    gastado = 2.0 * (len(t) * 30.0) / 3600 / mis.eta_carga
    assert (1 - soc[-1]) * e_bat == pytest.approx(gastado, rel=1e-6)
    mis = P.Mision(p_luz_w=10.0)
    t, soc, _, _ = P.simular(mis, lambda k, u, s: 0.0, n_orbitas=2)
    assert soc.min() == pytest.approx(1.0)


def test_bateria_mj1():
    b = P.Bateria(s=2, p=1)
    assert b.energia_wh == pytest.approx(2 * 3.35 * 3.635)
    assert 200 < b.wh_kg < 300
    assert 5400 < P.orbitas_por_anio(500) < 5700


def test_cap10_imprime_json():
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap10.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["cic_bol_vmp"] == "2 400 mV"
    assert all(isinstance(v, str) for v in d.values())


def test_parametricos_10():
    a = generar("10", "estudiante-a", True)
    assert a == generar("10", "estudiante-a", True)
    assert a != generar("10", "estudiante-b", True)
    for i in range(30):
        enun, sol = cap10.eclipse_bateria(rng_de(f"e{i}", "10",
                                                 "eclipse_bateria"))
        assert "Wh" in sol and "%" in sol


def test_kit_ia_cap10():
    err = json.loads((REPO / "ia/errores/cap10.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("10-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap, f"{i} no está en la tabla del capítulo"
    filas = (REPO / "ia/tarjetas/cap10.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
