"""Genera datos/flatsat_sintetico.csv: una grabación SINTÉTICA del
FlatSat del capítulo 14 (no es una medida real). Imita lo que imprime
laboratorios/pico/flatsat.py: 300 s con la placa quieta y 180 s
girándola a mano, a 10 Hz.

Modelo de los sensores (hojas de datos del capítulo 14):
- giróscopo ICM-20948, ±250 °/s: 131 LSB/(°/s); ruido 0,015 °/s/√Hz
  con ancho de banda de ruido de 10 Hz; sesgo dentro de ±5 °/s;
- magnetómetro LIS3MDL, ±4 gauss: 6842 LSB/gauss; ruido 3,2 mgauss
  (X, Y) y 4,1 mgauss (Z); desplazamiento de cero dentro de ±1 gauss.
Sesgos, desplazamientos y campo local son hipótesis (semilla 2026).
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import actitud as A  # noqa: E402

SEMILLA = 2026
FS = 10.0
T_QUIETO, T_GIRO = 300.0, 180.0
SESGO_G = np.array([0.8, -1.2, 0.4])            # °/s (hipótesis)
OFFSET_M = np.array([35.0, -60.0, 20.0])        # μT (hipótesis)
RUIDO_G = 0.015 * math.sqrt(10.0)               # °/s por muestra
RUIDO_M = np.array([0.32, 0.32, 0.41])          # μT


def campo_local():
    """Campo del dipolo en Barcelona (41,39° N, 2,17° E) en μT, en
    ejes ECEF: la «mesa» del laboratorio."""
    lat, lon = math.radians(41.39), math.radians(2.17)
    r = 6378.137 * np.array([math.cos(lat) * math.cos(lon),
                             math.cos(lat) * math.sin(lon),
                             math.sin(lat)])
    return A.campo_dipolo_ecef(r) * 1e6


def generar(ruta):
    rng = np.random.default_rng(SEMILLA)
    b = campo_local()
    n = int((T_QUIETO + T_GIRO) * FS)
    q = np.array([1.0, 0, 0, 0])
    w = np.zeros(3)
    t = 0.0
    filas = []
    for k in range(n):
        dt = 1 / FS + rng.uniform(-0.002, 0.002)    # fluctuación
        if t >= T_QUIETO + 5.0:                      # giro a mano
            w = 0.9 * w + rng.normal(0, 0.25, 3)     # rad/s
        g = (np.degrees(w) + SESGO_G + rng.normal(0, RUIDO_G, 3))
        m = A.actitud(q) @ b + OFFSET_M + rng.normal(0, RUIDO_M)
        g = np.round(g * 131) / 131
        m = np.round(m / 100 * 6842) / 6842 * 100
        filas.append([round(t, 3)] + [round(x, 4) for x in g]
                     + [round(x, 3) for x in m])
        ang = np.linalg.norm(w) * dt
        if ang > 0:
            q = A.q_normal(A.q_mult(q, A.q_eje_angulo(w, ang)))
        t += dt
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        f.write("# SINTÉTICO: generado por datos/generar_flatsat.py, "
                "semilla 2026\n")
        wr = csv.writer(f)
        wr.writerow(["t_s", "gx", "gy", "gz", "mx", "my", "mz"])
        wr.writerows(filas)
    return len(filas)


if __name__ == "__main__":
    ruta = Path(__file__).resolve().parent / "flatsat_sintetico.csv"
    print(generar(ruta), "filas en", ruta.name)
