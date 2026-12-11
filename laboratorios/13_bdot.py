"""Laboratorio 13: estabilización tras la separación con B-dot.

Un 3U homogéneo sale del contenedor girando a unos 10 °/s (hipótesis)
en una órbita heliosíncrona de 500 km. Un magnetómetro mide el campo
(dipolo del IGRF-14, misiones.actitud) y tres magnetopares crean el
dipolo m = −k·dB/dt, saturado en ±m_max por eje. Se comparan varias
ganancias, un magnetopar más débil y el ruido del magnetómetro.
Escribe resultados/13_bdot.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import actitud as A  # noqa: E402
from misiones.orbita import R_T, periodo  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
H_KM, INC_DEG = 500.0, 97.4
I3U = A.inercia_caja(6.0, 0.100, 0.100, 0.3405)
W0 = np.radians([6.0, -5.0, 6.0])     # |ω0| ≈ 9,8 °/s (hipótesis)
M_MAX = 0.2                           # A·m² por eje (hipótesis)
K_BASE = 1e5                          # A·m²·s/T
RUIDO_T = 320e-9                      # LIS3MDL, 3,2 mgauss
CASOS = {
    "base": dict(k=K_BASE, m_max=M_MAX),
    "k_baja": dict(k=2e4, m_max=M_MAX),
    "k_alta": dict(k=5e5, m_max=M_MAX),
    "m_debil": dict(k=K_BASE, m_max=0.05),
    "ruido": dict(k=K_BASE, m_max=M_MAX, ruido_t=RUIDO_T),
}


def resumen(s, t_orb):
    t, wn = s["t"], np.degrees(s["wn"])
    bajo = np.nonzero(wn < 1.0)[0]
    ultima = t > t[-1] - t_orb
    return {"t": t[::6].tolist(), "w_deg_s": wn[::6].tolist(),
            "t_1grado_min": (float(t[bajo[0]] / 60) if bajo.size
                             else None),
            "w_final_deg_s": float(wn[ultima].mean()),
            "m_medio": float(np.abs(s["m"]).mean()),
            "frac_saturado": float((np.abs(s["m"]) >= 0.999 *
                                    np.abs(s["m"]).max()).mean())}


def main(orbitas=4):
    t_orb = periodo(R_T + H_KM)
    res = {"t_orbita_s": t_orb, "w0_deg_s": float(
        np.degrees(np.linalg.norm(W0))), "m_max": M_MAX,
        "inc_deg": INC_DEG, "h_km": H_KM, "casos": {}}
    for nombre, p in CASOS.items():
        s = A.simular_bdot(I3U, W0, H_KM, INC_DEG, orbitas * t_orb,
                           dt=1.0, **p)
        res["casos"][nombre] = {**p, **resumen(s, t_orb)}
        c = res["casos"][nombre]
        print(f"{nombre:8s} <1°/s a los {c['t_1grado_min']} min; "
              f"final {c['w_final_deg_s']:.3f} °/s")
    n = 2 * math.pi / t_orb
    res["dos_n_deg_s"] = math.degrees(2 * n)
    (REPO / "resultados/13_bdot.json").write_text(
        json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
