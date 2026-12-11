"""Figura 4.3: traza en tierra de una órbita heliosíncrona de 500 km
durante tres vueltas (Kepler + J₂, Tierra que gira). Cada vuelta
cruza el ecuador más al oeste."""
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import orbita as O  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

h = 500.0
a = O.R_T + h
i = O.inclinacion_heliosincrona(h)
el = (a, 0.0, i, 0.0, 0.0, 0.0)
t = np.linspace(0, 3 * O.periodo(a), 1500)
lat, lon = [], []
for tk in t:
    r, _ = O.propagar_j2(el, tk)
    re = O.eci_a_ecef(r, O.OMEGA_T * tk)       # θ = 0 en t = 0
    la, lo, _ = O.ecef_a_geodesicas(re)
    lat.append(la)
    lon.append(lo)
lon = np.array(lon)
lat = np.array(lat)
corte = np.where(np.abs(np.diff(lon)) > 180)[0] + 1
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.4))
for k, (p, q) in enumerate(zip(np.r_[0, corte], np.r_[corte, len(t)])):
    ax.plot(lon[p:q], lat[p:q], color="0", lw=0.9)
nodos = [k for k in range(1, len(t)) if lat[k - 1] < 0 <= lat[k]]
for n, k in enumerate([0] + nodos):
    ax.plot(lon[k], 0, "o", ms=3, color="0.4")
    ax.annotate(str(n + 1), (lon[k], 0), (lon[k] + 2, 6), fontsize=7)
ax.axhline(0, color="0.7", lw=0.5)
ax.text(-176, -45, "1, 2, 3: nodo ascendente\nde cada vuelta",
        fontsize=7)
ax.set_xlim(-180, 180)
ax.set_ylim(-90, 90)
ax.set_xticks(range(-180, 181, 60))
ax.set_yticks(range(-90, 91, 30))
ax.set_xlabel("Longitud (°)")
ax.set_ylabel("Latitud (°)")
ax.grid(color="0.9", lw=0.4)
fig.tight_layout()
estilo.guardar(fig, "04-traza.png")
