"""Pruebas del capítulo 13: TRIAD, QUEST, MEKF, campo y B-dot."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap13
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import actitud as A

REPO = Path(__file__).resolve().parents[1]


def _caso(rng):
    q = A.q_normal(rng.normal(size=4))
    q = q if q[0] >= 0 else -q
    r = [A.q_normal(rng.normal(size=3)) for _ in range(3)]
    return q, A.actitud(q), r


def test_triad_sin_ruido_exacto():
    rng = np.random.default_rng(2026)
    for _ in range(100):
        q, At, r = _caso(rng)
        Ae = A.triad(At @ r[0], At @ r[1], r[0], r[1])
        assert np.allclose(Ae, At, atol=1e-12)


def test_quest_y_davenport_coinciden_con_la_actitud():
    rng = np.random.default_rng(1)
    for _ in range(100):
        q, At, r = _caso(rng)
        b = [At @ x for x in r]
        w = [0.5, 0.3, 0.2]
        qd = A.davenport(b, r, w)
        qq, lam = A.quest(b, r, w)
        assert A.angulo_entre(qd, q) < 1e-9
        assert A.angulo_entre(qq, q) < 1e-9
        assert lam == pytest.approx(1.0)          # sin ruido, λ = Σw


def test_quest_con_ruido_mejor_o_igual_que_triad():
    """En media, la solución de Wahba con pesos no es peor que TRIAD."""
    rng = np.random.default_rng(3)
    et, eq = [], []
    for _ in range(400):
        q, At, r = _caso(rng)
        s1, s2 = 0.02, 0.01
        b1 = A.q_normal(At @ r[0] + rng.normal(0, s1, 3))
        b2 = A.q_normal(At @ r[1] + rng.normal(0, s2, 3))
        et.append(A.angulo_entre(A.q_de_actitud(
            A.triad(b1, b2, r[0], r[1])), q))
        qq, _ = A.quest([b1, b2], r[:2], [1 / s1 ** 2, 1 / s2 ** 2])
        eq.append(A.angulo_entre(qq, q))
    assert np.mean(eq) <= np.mean(et) * 1.02


def test_mekf_converge_y_estima_sesgo():
    rng = np.random.default_rng(5)
    q = A.q_eje_angulo([1, 0, 0], 0.2)
    sesgo = np.radians([1.0, -0.5, 0.3])
    f = A.MEKF(A.q_mult(q, A.q_eje_angulo([0, 1, 0], 0.1)),
               np.zeros(3), np.diag([0.01] * 3 + [1e-3] * 3),
               1e-4, 1e-7)
    r1, r2 = np.array([1.0, 0, 0]), np.array([0.0, 0, 1])
    for _ in range(300):
        f.propagar(sesgo + rng.normal(0, 1e-4 / math.sqrt(0.1), 3), 0.1)
        f.actualizar(A.q_normal(A.actitud(q) @ r1
                                + rng.normal(0, 0.005, 3)), r1, 0.005)
        f.actualizar(A.q_normal(A.actitud(q) @ r2
                                + rng.normal(0, 0.005, 3)), r2, 0.005)
    assert A.angulo_entre(f.q, q) < math.radians(0.5)
    assert np.allclose(f.beta, sesgo, atol=math.radians(0.05))


def test_bdot_disipa_energia():
    """Con m = k·ω × B (B-dot ideal), dE/dt = −k·B²·|ω⊥|² ≤ 0."""
    rng = np.random.default_rng(7)
    for _ in range(50):
        w, b = rng.normal(size=3), rng.normal(size=3)
        m = 1e3 * np.cross(w, b)
        assert w @ np.cross(m, b) <= 1e-12


def test_bdot_frena_hasta_dos_n():
    I = A.inercia_caja(6.0, 0.1, 0.1, 0.3405)
    s = A.simular_bdot(I, np.radians([5, -4, 5]), 500, 97.4, 3000.0,
                       k=1e5, m_max=0.2, cada=50)
    assert s["wn"][-1] < 0.25 * s["wn"][0]
    assert np.abs(s["m"]).max() <= 0.2 + 1e-12


def test_resultados_y_calculos_13():
    B = json.loads((REPO / "resultados/13_bdot.json").read_text())
    base = B["casos"]["base"]
    assert base["w_final_deg_s"] < 2 * B["dos_n_deg_s"]
    D = json.loads((REPO / "resultados/13_determinacion.json").read_text())
    assert D["mc20"]["quest"]["rms"] > D["mc90"]["quest"]["rms"]
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap13.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["lis_ruido_nT"] == "320 nT"
    assert all(isinstance(v, str) for v in d.values())


def test_parametricos_13():
    a = generar("13", "estudiante-a", True)
    assert a == generar("13", "estudiante-a", True)
    assert a != generar("13", "estudiante-b", True)
    for i in range(20):
        enun, sol = cap13.triad(rng_de(f"t{i}", "13", "triad"))
        assert "un giro de" in sol


def test_kit_ia_cap13():
    err = json.loads((REPO / "ia/errores/cap13.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("13-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap
    filas = (REPO / "ia/tarjetas/cap13.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
