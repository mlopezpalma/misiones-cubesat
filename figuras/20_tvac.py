"""Figura 20.3: ensayo de vacío térmico de un 3U de 4 kg modelado
como un solo nodo radiativo (hipótesis del capítulo): la camisa de la
cámara y el satélite durante cuatro ciclos con mesetas de 4 h."""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import ait as A  # noqa: E402
from misiones import cubesat as C  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

ts = np.arange(0, 44 * 3600, 10.0)
ent, fin = A.perfil_tvac(ts, 50.0, -20.0, 4.0, 1.0, 4)
sat = A.simular_tvac(ts, ent, 4.0, 900.0, 0.85,
                     C.FORMATOS["3U"].superficie_m2)
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.4))
ax.plot(ts / 3600, ent, color="0.6", lw=1.2, label="camisa")
ax.plot(ts / 3600, sat, color="0", lw=0.9, label="satélite")
for t, nom in ((40, "AFT máx."), (-10, "AFT mín.")):
    ax.axhline(t, color="0", ls=":", lw=0.6)
    ax.text(42.5, t + 1.5, nom, fontsize=7, ha="right")
ax.set_xlabel("Tiempo (h)")
ax.set_ylabel("Temperatura (°C)")
ax.set_xlim(0, fin / 3600 + 1)
ax.legend(frameon=False, ncol=2, loc="lower center",
          bbox_to_anchor=(0.5, 1.0))
fig.tight_layout()
estilo.guardar(fig, "20-tvac.png")
