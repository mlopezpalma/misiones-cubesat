"""Figura 8.1: perfiles de vibración aleatoria de GEVS
(GSFC-STD-7000B, tablas 2.4-3 y 2.4-4) en ejes log-log, y respuesta
de un oscilador de 250 Hz con Q = 10 al perfil de calificación."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import lanzamiento as L  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

f = np.geomspace(20, 2000, 400)
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.6))
casos = [("calificación", L.GEVS_CALIF, "0", "-"),
         ("aceptación", L.GEVS_ACEPT, "0.35", "--"),
         ("mano de obra", L.GEVS_MANO_OBRA, "0.55", ":")]
for nombre, p, c, ls in casos:
    g = f"{L.grms(p):.1f}".replace(".", ",")
    ax.loglog(f, L.asd(p, f), color=c, ls=ls, label=f"{nombre}: {g} grms")
resp = L.transmisibilidad2(f, 250, 10) * L.asd(L.GEVS_CALIF, f)
ax.loglog(f, resp, color="0.7", lw=0.8,
          label="respuesta de un modo de 250 Hz, Q = 10")
ax.set_xlabel("Frecuencia (Hz)")
ax.set_ylabel("ASD (g²/Hz)")
ax.set_ylim(1e-3, 30)
ax.legend(frameon=False, fontsize=7, loc="upper right")
estilo.coma(ax, "y")
fig.tight_layout()
estilo.guardar(fig, "08-perfiles.png")
