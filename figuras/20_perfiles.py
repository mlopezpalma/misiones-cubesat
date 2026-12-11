"""Figura 20.1: perfiles de vibración aleatoria de GEVS (tabla 2.4-3,
calificación y aceptación; tabla 2.4-4, mínimo de mano de obra)."""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import ait as A  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

f = np.geomspace(20, 2000, 400)
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.6))
for p, est, nom in ((A.GEVS_CALIF, "-", "Calificación"),
                    (A.GEVS_ACEPT, "--", "Aceptación"),
                    (A.GEVS_MANO_OBRA, ":", "Mínimo de mano de obra")):
    g = A.grms(p)
    ax.loglog(f, A.asd(p, f), est, color="0",
              label=f"{nom} ({g:.1f} grms)".replace(".", ","))
ax.set_xlabel("Frecuencia (Hz)")
ax.set_ylabel("ASD (g²/Hz)")
ax.set_xlim(20, 2000)
ax.set_ylim(0.005, 0.3)
ax.axvspan(171, 189, color="0.85", lw=0)
ax.text(195, 0.21, "tarjeta de 180 Hz", fontsize=7)
for eje in ("x", "y"):
    estilo.coma(ax, eje)
ax.legend(frameon=False, loc="lower center")
fig.tight_layout()
estilo.guardar(fig, "20-perfiles.png")
