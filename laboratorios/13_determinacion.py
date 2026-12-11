"""Capítulo 13: determinación de la actitud con vectores (TRIAD y
QUEST, Monte Carlo) y con un filtro de Kalman multiplicativo (MEKF)
que une el giróscopo con el sensor de Sol y el magnetómetro.

Sensores: magnetómetro con el ruido de la hoja de datos del LIS3MDL
(3,2 mgauss = 320 nT, ejes X e Y, ±12 gauss, modo de máximo
rendimiento; ST DocID024204); giróscopo con la densidad de ruido del
ICM-20948 (0,015 °/s/√Hz; TDK DS-000189 v1.3). El ruido del sensor
de Sol (1°) y el sesgo del giróscopo son HIPÓTESIS del capítulo.
Escribe resultados/13_determinacion.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import actitud as A  # noqa: E402
from misiones.orbita import R_T  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
SEMILLA = 2026
H_KM, INC_DEG = 500.0, 97.4          # órbita del ejemplo
SIG_SOL = math.radians(1.0)          # hipótesis: sensor de Sol burdo
RUIDO_MAG_T = 320e-9                 # LIS3MDL, 3,2 mgauss por eje
SIG_GIRO = math.radians(0.015)       # rad/s/√Hz, ICM-20948
SESGO = np.radians([2.0, -1.5, 1.0])  # hipótesis, dentro de ±5 °/s


def medir(v, sigma, rng):
    """Vector unitario medido: ruido gaussiano por eje y normaliza."""
    m = v + rng.normal(0, sigma, 3)
    return m / np.linalg.norm(m)


def montecarlo(angulo_deg, n=2000, rng=None):
    """Errores de TRIAD (Sol primero o campo primero) y QUEST para
    dos vectores de referencia separados angulo_deg grados."""
    rng = rng or np.random.default_rng(SEMILLA)
    b_mod = A.campo_dipolo_mod(H_KM)
    sig_mag = RUIDO_MAG_T / b_mod            # rad, por eje
    err = {"triad_sol": [], "triad_mag": [], "quest": []}
    a = math.radians(angulo_deg)
    for _ in range(n):
        q = A.q_normal(rng.normal(size=4))
        At = A.actitud(q)
        r1 = A.q_normal(rng.normal(size=3))
        p = np.cross(r1, A.q_normal(rng.normal(size=3)))
        p /= np.linalg.norm(p)
        r2 = math.cos(a) * r1 + math.sin(a) * p
        b1 = medir(At @ r1, SIG_SOL, rng)
        b2 = medir(At @ r2, sig_mag, rng)
        for k, Ae in (("triad_sol", A.triad(b1, b2, r1, r2)),
                      ("triad_mag", A.triad(b2, b1, r2, r1))):
            err[k].append(A.angulo_entre(A.q_de_actitud(Ae), q))
        w = np.array([1 / SIG_SOL ** 2, 1 / sig_mag ** 2])
        qq, _ = A.quest([b1, b2], [r1, r2], w / w.sum())
        err["quest"].append(A.angulo_entre(qq, q))
    res = {"angulo_deg": angulo_deg, "sig_mag_deg": math.degrees(sig_mag)}
    for k, v in err.items():
        v = np.degrees(np.array(v))
        res[k] = {"rms": float(np.sqrt((v ** 2).mean())),
                  "p95": float(np.percentile(v, 95)),
                  "muestras": v[:400].tolist()}
    return res


def sol_eci():
    """Dirección del Sol, fija en ECI durante la simulación (β ≈ 0
    para la órbita del ejemplo: el Sol en el plano de la órbita)."""
    return np.array([1.0, 0.0, 0.0])


def en_sombra(r_km, s):
    """Sombra cilíndrica de la Tierra."""
    return (r_km @ s < 0
            and np.linalg.norm(r_km - (r_km @ s) * s) < R_T)


def mekf(t_fin=5700.0, dt=0.1, dt_med=1.0, rng=None):
    """Una órbita del filtro: el satélite gira despacio, el giróscopo
    tiene sesgo y ruido, y llegan medidas de Sol (fuera del eclipse)
    y de campo magnético cada dt_med segundos."""
    rng = rng or np.random.default_rng(SEMILLA + 1)
    inc = math.radians(INC_DEG)
    s = sol_eci()
    q = A.q_eje_angulo([1, 2, 3], 0.7)
    w = np.radians([0.3, -0.2, 0.4])          # giro lento, hipótesis
    I = A.inercia_caja(6.0, 0.1, 0.1, 0.3405)
    q0 = A.q_mult(q, A.q_eje_angulo([1, -1, 0.5], math.radians(10)))
    P0 = np.diag([math.radians(10) ** 2] * 3
                 + [math.radians(5) ** 2] * 3)
    f = A.MEKF(q0, np.zeros(3), P0, SIG_GIRO, 1e-6)
    b_mod = A.campo_dipolo_mod(H_KM)
    sig_mag = RUIDO_MAG_T / b_mod
    n = int(round(t_fin / dt))
    cada = int(round(dt_med / dt))
    sal = {"t": [], "err_deg": [], "sig3_deg": [], "sesgo_deg_s": [],
           "sombra": [],
           "err_inicial_deg": math.degrees(A.angulo_entre(q0, q))}
    for k in range(n + 1):
        t = k * dt
        r, b_i = A.campo_eci(H_KM, inc, t)
        sombra = en_sombra(r, s)
        if k % cada == 0:
            At = A.actitud(q)
            bi = b_i / np.linalg.norm(b_i)
            f.actualizar(medir(At @ bi, sig_mag, rng), bi, sig_mag)
            if not sombra:
                f.actualizar(medir(At @ s, SIG_SOL, rng), s, SIG_SOL)
            sal["t"].append(t)
            sal["err_deg"].append(math.degrees(A.angulo_entre(f.q, q)))
            sal["sig3_deg"].append(math.degrees(
                3 * math.sqrt(np.trace(f.P[:3, :3]) / 3)))
            sal["sesgo_deg_s"].append(np.degrees(f.beta).tolist())
            sal["sombra"].append(bool(sombra))
        if k == n:
            break
        w_med = w + SESGO + rng.normal(0, SIG_GIRO / math.sqrt(dt), 3)
        f.propagar(w_med, dt)
        q, w = A.paso_rk4(q, w, I, dt)
    sal["sesgo_real_deg_s"] = np.degrees(SESGO).tolist()
    sal["sig_mag_deg"] = math.degrees(sig_mag)
    return sal


def main():
    rng = np.random.default_rng(SEMILLA)
    res = {"mc90": montecarlo(90, rng=rng), "mc20": montecarlo(20, rng=rng),
           "mekf": mekf(), "sig_sol_deg": math.degrees(SIG_SOL),
           "ruido_mag_nT": RUIDO_MAG_T * 1e9,
           "sig_giro_deg_rhz": math.degrees(SIG_GIRO)}
    (REPO / "resultados/13_determinacion.json").write_text(
        json.dumps(res, indent=1))
    for k in ("mc90", "mc20"):
        m = res[k]
        print(k, {x: round(m[x]["rms"], 3)
                  for x in ("triad_sol", "triad_mag", "quest")})
    e = np.array(res["mekf"]["err_deg"])
    print(f"MEKF: error final {e[-1]:.3f}°, sesgo "
          f"{np.round(res['mekf']['sesgo_deg_s'][-1], 3)} °/s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
