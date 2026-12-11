"""Laboratorio 12: el giro libre de un CubeSat.

Parte A. Un 6U homogéneo (tres momentos de inercia distintos) gira
alrededor de cada eje principal con una perturbación pequeña:
alrededor del mayor y del menor el giro es estable; alrededor del
intermedio, se vuelca (efecto Dzhanibekov). Se comprueba que la
energía y el momento angular se conservan.
Parte B. Un 3U gira alrededor de su eje largo (el de menor momento)
y pierde energía en sus partes flexibles (modelo de sumidero de
energía de Likins, 1966): acaba girando alrededor de un eje
transversal, como el Explorer 1 en 1958.
Escribe resultados/12_giro_libre.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import actitud as A  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
W0 = math.radians(10.0)        # 10 °/s: giro inicial (hipótesis)
EPS = 1e-3                     # perturbación relativa


def parte_a(t_fin=300.0, dt=0.05):
    """Giro alrededor de cada eje principal de un 6U de 12 kg."""
    I = A.inercia_caja(12.0, 0.2263, 0.100, 0.366)
    res = {"I": np.diag(I).tolist(), "casos": {}}
    for eje in range(3):
        w0 = np.full(3, EPS * W0)
        w0[eje] = W0
        t, q, w = A.giro_libre(I, w0, t_fin, dt)
        E = np.array([A.energia(x, I) for x in w])
        L = np.array([A.momento(a, b, I) for a, b in zip(q, w)])
        Ln = np.linalg.norm(L, axis=1)
        frac = np.abs(w[:, eje]) / np.linalg.norm(w, axis=1)
        vuelco = t[np.argmax(frac < 0.5)] if frac.min() < 0.5 else None
        res["casos"][str(eje)] = {
            "t": t[::20].tolist(), "w": w[::20].tolist(),
            "deriva_E": float(np.ptp(E) / E[0]),
            "deriva_L": float(np.ptp(Ln) / Ln[0]),
            "frac_min": float(frac.min()),
            "t_vuelco": None if vuelco is None else float(vuelco)}
    return res


def par_sumidero(c):
    """Par interno que disipa energía sin cambiar |L| (en ejes del
    cuerpo): τ = c·L × (L × ω)/|L|². ω·τ ≤ 0 y L·τ = 0."""
    def par(t, q, w, I):
        L = I @ w
        return c * np.cross(L, np.cross(L, w)) / (L @ L)
    return par


def parte_b(c=2e-4, t_fin=1500.0, dt=0.1):
    """3U de 6 kg girando alrededor de su eje largo con nutación
    pequeña y un sumidero de energía."""
    I = A.inercia_caja(6.0, 0.100, 0.100, 0.3405)
    w = np.array([0.02 * W0, 0.0, W0])
    q = np.array([1.0, 0, 0, 0])
    f = par_sumidero(c)
    L0 = np.linalg.norm(A.momento(q, w, I))
    ts, nut, en = [], [], []
    n = int(t_fin / dt)
    for k in range(n + 1):
        if k % 20 == 0:
            Lc = I @ w
            ts.append(k * dt)
            nut.append(math.degrees(math.acos(
                abs(Lc[2]) / np.linalg.norm(Lc))))
            en.append(A.energia(w, I))
        q, w = A.paso_rk4(q, w, I, dt,
                          lambda t, qq, ww: f(t, qq, ww, I))
    L1 = np.linalg.norm(A.momento(q, w, I))
    Imin, Imax = I[2, 2], I[0, 0]
    return {"I": np.diag(I).tolist(), "c": c, "t": ts,
            "nutacion_deg": nut, "energia": en,
            "E_ratio_teoria": Imin / Imax,
            "E_ratio_sim": en[-1] / en[0],
            "deriva_L": abs(L1 - L0) / L0,
            "t_90": ts[int(np.argmax(np.array(nut) > 80))]}


def main():
    res = {"parte_a": parte_a(), "parte_b": parte_b(),
           "w0_deg_s": math.degrees(W0), "eps": EPS}
    salida = REPO / "resultados/12_giro_libre.json"
    salida.write_text(json.dumps(res, indent=1))
    for e, c in res["parte_a"]["casos"].items():
        print(f"eje {e}: fracción mínima {c['frac_min']:.3f}, "
              f"vuelco {c['t_vuelco']}, ΔE/E {c['deriva_E']:.1e}")
    b = res["parte_b"]
    print(f"sumidero: E final/E inicial {b['E_ratio_sim']:.3f} "
          f"(teoría {b['E_ratio_teoria']:.3f}), t80 {b['t_90']:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
