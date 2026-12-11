"""Figura 2.2: masa final del satélite de ejemplo (datos inventados)
en el Monte Carlo del laboratorio 2, con crecimientos independientes
y totalmente correlados (resultados/02_requisitos.json)."""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/02_requisitos.json").read_text())
h = L["histograma"]
b = np.array(h["bordes_g"]) / 1e3
c = (b[:-1] + b[1:]) / 2
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.4))
n = sum(h["cuentas"])
ax.step(c, np.array(h["cuentas"]) / n, where="mid", color="0",
        label="crecimientos independientes")
ax.step(c, np.array(h["cuentas_correlado"]) / n, where="mid",
        color="0.5", ls="--", label="crecimientos correlados")
m = L["masa"]
for x, t, ls in ((m["basica_g"], "básica", ":"),
                 (m["prevista_g"], "prevista", "-."),
                 (6000, "admisible", "-")):
    ax.axvline(x / 1e3, color="0.3", lw=0.7, ls=ls)
    ax.text(x / 1e3 + 0.02, ax.get_ylim()[1] * 0.55, t, fontsize=7,
            rotation=90, va="top")
ax.set_xlabel("Masa final del satélite (kg)")
ax.set_ylabel("Fracción de casos")
ax.legend(frameon=False, loc="upper left", fontsize=7)
estilo.coma(ax, "x", 1)
estilo.coma(ax, "y", 2)
fig.tight_layout()
estilo.guardar(fig, "02-montecarlo.png")
