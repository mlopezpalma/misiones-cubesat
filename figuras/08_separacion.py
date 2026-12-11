"""Figura 8.3: movimiento relativo (Clohessy-Wiltshire) de un CubeSat
expulsado a 1,5 m/s (HIPÓTESIS) desde una órbita circular de 500 km,
hacia delante o hacia arriba, durante una vuelta. Los puntos marcan
30 y 45 min, las esperas de la CDS para desplegar y para emitir."""
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import lanzamiento as L  # noqa: E402
from misiones.orbita import MU, R_T, periodo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

a = (R_T + 500.0) * 1e3
n = math.sqrt(MU * 1e9 / a ** 3)
t = np.linspace(0, periodo(R_T + 500.0), 600)
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.6))
for nombre, dvr, dva, c, ls in (("hacia delante", 0, 1.5, "0", "-"),
                                ("hacia arriba", 1.5, 0, "0.45", "--")):
    x, y = L.cw(dvr, dva, n, t)
    ax.plot(y / 1e3, x / 1e3, color=c, ls=ls, label=nombre)
    for tm, mk in ((30, "o"), (45, "s")):
        xx, yy = L.cw(dvr, dva, n, tm * 60)
        ax.plot(yy / 1e3, xx / 1e3, mk, color=c, ms=3.5)
ax.plot(0, 0, "k+", ms=6)
ax.set_xlabel("A lo largo de la órbita (km; + hacia delante)")
ax.set_ylabel("Radial (km; + hacia arriba)")
ax.legend(frameon=False, fontsize=7, loc="lower left")
ax.text(0.98, 0.95, "○ 30 min   □ 45 min", transform=ax.transAxes,
        ha="right", va="top", fontsize=7)
estilo.coma(ax, "y")
fig.tight_layout()
estilo.guardar(fig, "08-separacion.png")
