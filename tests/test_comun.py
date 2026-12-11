"""Pruebas de la biblioteca común, el diagnóstico y el generador."""
import json
from pathlib import Path

import pytest

from misiones.estadistica import wald, wilson
from misiones.formato import con, es, pc

REPO = Path(__file__).resolve().parents[1]


def test_formato():
    assert es(12345.678, 2) == "12 345,68"
    assert es(-0.5, 1) == "−0,5"
    assert con(2, "kg", 1) == "2,0 kg"
    assert pc(0.253) == "25,3 %"


def test_wilson_casos_limite():
    lo, hi = wilson(0, 5)
    assert lo == 0 and 0 < hi < 1
    lo, hi = wilson(5, 5)
    assert hi == 1 and 0 < lo < 1
    # Wald se anula con k = n; Wilson no
    assert wald(5, 5) == (1.0, 1.0)
    with pytest.raises(ValueError):
        wilson(3, 2)


def test_wilson_valor_conocido():
    # 2 de 3 con z = 1,96: [0,208; 0,939] (Agresti y Coull, 1998)
    lo, hi = wilson(2, 3)
    assert lo == pytest.approx(0.2077, abs=1e-3)
    assert hi == pytest.approx(0.9385, abs=1e-3)


def test_wilson_cobertura_montecarlo():
    import numpy as np
    rng = np.random.default_rng(1)
    n, p = 20, 0.8
    k = rng.binomial(n, p, 4000)
    dentro = [wilson(int(x), n)[0] <= p <= wilson(int(x), n)[1]
              for x in k]
    assert 0.92 < sum(dentro) / len(dentro) < 0.98


def test_diagnostico():
    import importlib.util
    ruta = REPO / "ia/diagnostico/diagnostico.py"
    spec = importlib.util.spec_from_file_location("diag", ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    banco = json.loads((REPO / "ia/diagnostico/parte1.json").read_text())
    claves = [p["clave"] for p in banco["preguntas"]]
    assert 8 <= len(claves) <= 12
    r = m.corregir(banco, claves)
    assert r["aciertos"] == len(claves)
    assert r["itinerario"] == "ampliacion"
    r = m.corregir(banco, [(c + 1) % 4 for c in claves])
    assert r["itinerario"] == "refuerzo" and r["temas_a_reforzar"]
    for p in banco["preguntas"]:
        assert 0 <= p["clave"] < len(p["opciones"])
