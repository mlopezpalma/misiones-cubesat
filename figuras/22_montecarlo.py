"""Figura 22.1: duración del proyecto de ejemplo (datos INVENTADOS)
en 20 000 simulaciones de Monte Carlo, frente a la cuenta con las
duraciones probables y con las medias de PERT."""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/22_proyecto.json").read_text())
x = np.array(L["muestras"])
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.4))
ax.hist(x, bins=50, color="0.8", ec="0.5", lw=0.3, density=True)
alto = ax.get_ylim()[1]
for v, est, nom in ((L["fin_probable"], ":", "probables"),
                    (L["fin_pert"], "-.", "medias PERT"),
                    (L["p80"], "--", "P80"),
                    (L["plazo"], "-", "plazo")):
    ax.axvline(v, color="0", ls=est, lw=0.9)
    ax.text(v + 0.6, alto * 0.92, nom, fontsize=7, rotation=90,
            va="top")
ax.set_xlabel("Duración del proyecto (semanas)")
ax.set_ylabel("Densidad")
ax.set_yticks([])
fig.tight_layout()
estilo.guardar(fig, "22-montecarlo.png")
