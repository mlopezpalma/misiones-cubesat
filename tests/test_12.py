"""Pruebas del capítulo 12: representación de la actitud, sólido rígido
y pares perturbadores (misiones.actitud)."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ejercicios import cap12
from ejercicios.comun import rng_de
from ejercicios.generar import generar
from misiones import actitud as A

REPO = Path(__file__).resolve().parents[1]


def _q(rng):
    q = A.q_normal(rng.normal(size=4))
    return q if q[0] >= 0 else -q


def test_cuaternion_y_matriz_ida_y_vuelta():
    rng = np.random.default_rng(2026)
    for _ in range(200):
        q = _q(rng)
        R = A.q_a_R(q)
        assert np.allclose(R @ R.T, np.eye(3), atol=1e-12)
        assert np.linalg.det(R) == pytest.approx(1.0)
        assert np.allclose(A.R_a_q(R), q, atol=1e-12)


def test_q_y_menos_q_misma_actitud():
    q = A.q_eje_angulo([1, 2, 3], 0.7)
    assert np.allclose(A.q_a_R(q), A.q_a_R(-q))


def test_composicion_no_conmuta():
    qz = A.q_eje_angulo([0, 0, 1], math.pi / 2)
    qx = A.q_eje_angulo([1, 0, 0], math.pi / 2)
    q = A.q_mult(qz, qx)
    assert np.allclose(q, [0.5, 0.5, 0.5, 0.5])
    assert np.allclose(A.q_a_R(q), A.q_a_R(qz) @ A.q_a_R(qx))
    assert not np.allclose(q, A.q_mult(qx, qz))


def test_euler_ida_y_vuelta_y_bloqueo():
    ang = np.radians([30, -40, 120])
    assert np.allclose(A.R_a_euler321(A.euler321_a_R(*ang)), ang)
    # con cabeceo de 90° solo cuenta guiñada − alabeo
    a = A.euler321_a_R(*np.radians([30, 90, 10]))
    b = A.euler321_a_R(*np.radians([20, 90, 0]))
    assert np.allclose(a, b, atol=1e-12)


def test_cinematica_rk4_giro_constante():
    q0 = A.q_eje_angulo([0, 1, 1], 0.3)
    w = np.array([0.02, -0.01, 0.03])
    t, Q, W = A.giro_libre(np.eye(3) * 0.05, w, 100.0, 0.5, q0)
    exacto = A.q_mult(q0, A.q_eje_angulo(w, np.linalg.norm(w) * 100))
    assert A.angulo_entre(Q[-1], exacto) < 1e-8


def test_conservacion_energia_y_momento():
    I = A.inercia_caja(12.0, 0.2263, 0.1, 0.366)
    t, Q, W = A.giro_libre(I, [0.1, 0.05, -0.08], 200.0, 0.05)
    E = [A.energia(w, I) for w in W]
    L = [A.momento(q, w, I) for q, w in zip(Q, W)]
    assert np.ptp(E) / E[0] < 1e-9
    assert np.abs(np.array(L) - L[0]).max() / np.linalg.norm(L[0]) < 1e-9


def test_eje_intermedio_inestable():
    I = A.inercia_caja(12.0, 0.2263, 0.1, 0.366)   # x es el intermedio
    d = np.diag(I)
    assert d[2] < d[0] < d[1]
    w0 = 0.2
    _, _, W = A.giro_libre(I, [w0, 1e-4, 1e-4], 150.0, 0.05)
    assert W[:, 0].min() < -0.9 * w0        # se ha volcado
    _, _, W = A.giro_libre(I, [1e-4, w0, 1e-4], 150.0, 0.05)
    assert W[:, 1].min() > 0.99 * w0        # el mayor es estable


def test_gradiente_de_gravedad():
    I = A.inercia_caja(6.0, 0.1, 0.1, 0.3405)
    # eje largo vertical o perpendicular: par nulo
    assert np.allclose(A.par_gradiente(I, [0, 0, 6878.0]), 0)
    assert np.allclose(A.par_gradiente(I, [6878.0, 0, 0]), 0)
    # a 45° del vertical, el máximo
    u = np.array([1, 0, 1]) / math.sqrt(2) * 6878.137
    tau = np.linalg.norm(A.par_gradiente(I, u))
    assert tau == pytest.approx(A.par_gradiente_max(I, 500.0), rel=1e-9)
    assert A.par_gradiente_max(I, 400) > A.par_gradiente_max(I, 800)


def test_dipolo_igrf():
    b_ec = A.campo_dipolo_mod(0.0)
    b_polo = A.campo_dipolo_mod(0.0, True)
    assert b_polo == pytest.approx(2 * b_ec)
    assert 29e-6 < A.B0_T < 30.5e-6
    lat, lon = A.polo_dipolo_deg()
    assert 80 < lat < 82 and -74 < lon < -71
    # sobre el polo norte geográfico el campo apunta hacia abajo
    b = A.campo_dipolo_ecef([0, 0, 7000.0])
    assert b[2] < 0
    # la magnitud cae como 1/r³
    b1 = np.linalg.norm(A.campo_dipolo_ecef([7000.0, 0, 0]))
    b2 = np.linalg.norm(A.campo_dipolo_ecef([14000.0, 0, 0]))
    assert b1 / b2 == pytest.approx(8.0, rel=1e-9)


def test_lab12_y_calculos():
    L = json.loads((REPO / "resultados/12_giro_libre.json").read_text())
    assert L["parte_a"]["casos"]["0"]["t_vuelco"] is not None
    b = L["parte_b"]
    assert b["E_ratio_sim"] == pytest.approx(b["E_ratio_teoria"],
                                             rel=0.05)
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap12.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["ej1_ang"] == "120°"
    assert all(isinstance(v, str) for v in d.values())


def test_parametricos_12():
    a = generar("12", "estudiante-a", True)
    assert a == generar("12", "estudiante-a", True)
    assert a != generar("12", "estudiante-b", True)
    for i in range(30):
        enun, sol = cap12.cuaternion(rng_de(f"e{i}", "12", "cuaternion"))
        assert "q = (" in sol


def test_kit_ia_cap12():
    err = json.loads((REPO / "ia/errores/cap12.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("12-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap
    filas = (REPO / "ia/tarjetas/cap12.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
