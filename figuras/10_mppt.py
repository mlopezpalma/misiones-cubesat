"""Figura 10.2: potencia de dos cadenas de tres células conectadas
directamente a la batería (DET) frente a su tensión, a varias
temperaturas, y la que daría un seguidor del punto de máxima
potencia con un 90 % de rendimiento (líneas horizontales)."""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import energia as P  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN * 0.7, 2.4))
vb = np.linspace(5.0, 8.4, 120)
for t, est in ((-20, ":"), (28, "-"), (60, "--"), (90, "-.")):
    d = P.ajustar_diodo(P.celula(t))
    p = [2 * P.potencia_directa(d, 3, v) for v in vb]
    et = f"{t} °C".replace("-", "−")
    ax.plot(vb, p, est, color="0", label=et)
    ax.axhline(0.9 * 6 * d.mpp()[2], ls=est, color="0.6", lw=0.8)
ax.set_xlabel("Tensión de la batería (V)")
ax.set_ylabel("Potencia entregada (W)")
ax.set_ylim(0, 21)
ax.legend(frameon=False, loc="lower left", fontsize=7)
estilo.coma(ax, "x", 1)
fig.tight_layout()
estilo.guardar(fig, "10-mppt.png")
