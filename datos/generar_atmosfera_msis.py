"""Genera datos/atmosfera_msis.csv: densidad media global de la
termosfera según NRLMSIS 2.1, con tres escenarios de actividad solar.

Necesita pymsis (0.13.0), que NO está en requirements.txt: el CSV ya
generado viaja con el repositorio y los capítulos solo lo leen. Para
regenerarlo: pip install pymsis==0.13.0 y
  python datos/generar_atmosfera_msis.py

Modelo: NRLMSIS 2.1 (Emmert et al., 2022, doi:10.1029/2022JA030896),
con el envoltorio pymsis.
Media global: rejilla de latitudes de −80° a 80° cada 10° (pesada con
cos φ) y longitudes cada 30° a una hora UTC fija, lo que equivale a
promediar sobre la hora local. Fecha: equinoccio de marzo de 2026.
Escenarios (hipótesis del libro, no predicciones):
  bajo  F10.7 = F10.7a = 70 sfu,  Ap = 4   (mínimo solar)
  medio F10.7 = F10.7a = 140 sfu, Ap = 9
  alto  F10.7 = F10.7a = 200 sfu, Ap = 15  (máximo solar fuerte)
Columnas: altitud (km) y, por escenario, densidad total (kg/m³) y
densidad numérica de oxígeno atómico (1/m³).
"""
from pathlib import Path

import numpy as np
import pymsis

ESCENARIOS = {"bajo": (70.0, 4.0), "medio": (140.0, 9.0),
              "alto": (200.0, 15.0)}
ALT = np.arange(100.0, 1201.0, 5.0)
LAT = np.arange(-80.0, 81.0, 10.0)
LON = np.arange(0.0, 360.0, 30.0)
FECHA = np.datetime64("2026-03-20T12:00")


def media_global(f107, ap):
    rho = np.zeros(len(ALT))
    n_o = np.zeros(len(ALT))
    w = np.cos(np.radians(LAT))
    for i, h in enumerate(ALT):
        la, lo = np.meshgrid(LAT, LON, indexing="ij")
        out = pymsis.calculate(
            np.full(la.size, FECHA), lo.ravel(), la.ravel(),
            np.full(la.size, h), np.full(la.size, f107),
            np.full(la.size, f107), np.full((la.size, 7), ap),
            version=2.1)
        out = out.reshape(len(LAT), len(LON), -1)
        pesos = w[:, None] * np.ones(len(LON))[None, :]
        rho[i] = np.average(out[..., 0], weights=pesos)
        n_o[i] = np.average(np.nan_to_num(out[..., 3]), weights=pesos)
    return rho, n_o


def main():
    cols = {"alt_km": ALT}
    for nombre, (f107, ap) in ESCENARIOS.items():
        rho, n_o = media_global(f107, ap)
        cols[f"rho_{nombre}"] = rho
        cols[f"nO_{nombre}"] = n_o
    ruta = Path(__file__).resolve().parent / "atmosfera_msis.csv"
    cab = ("# NRLMSIS 2.1 (pymsis 0.13.0), media global; generado por "
           "datos/generar_atmosfera_msis.py\n")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(cab)
        f.write(",".join(cols) + "\n")
        for i in range(len(ALT)):
            f.write(",".join(f"{cols[c][i]:.6g}" for c in cols) + "\n")
    print(ruta.name)


if __name__ == "__main__":
    main()
