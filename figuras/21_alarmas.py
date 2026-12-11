"""Figura 21.2: falsas alarmas al día de un límite a k·σ con ruido
gaussiano, una muestra por minuto, según la persistencia N."""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import operaciones as P  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

ks = np.linspace(1.5, 5, 200)
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.4))
for n, est in ((1, "-"), (2, "--"), (3, ":")):
    ax.semilogy(ks, [P.falsas_alarmas_dia(k, 1440, n) for k in ks],
                est, color="0", label=f"N = {n}")
ax.axhline(1 / 365, color="0.6", lw=0.8)
ax.text(4.95, 1 / 365 * 1.6, "una al año", fontsize=7, ha="right")
ax.set_xlabel("Límite a k·σ de la media")
ax.set_ylabel("Falsas alarmas al día")
ax.set_ylim(1e-8, 300)
estilo.coma(ax, "x")
ax.legend(frameon=False, title="Persistencia", title_fontsize=7)
fig.tight_layout()
estilo.guardar(fig, "21-alarmas.png")
