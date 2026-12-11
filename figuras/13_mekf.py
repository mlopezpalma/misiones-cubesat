"""Figura 13: una órbita del filtro de Kalman multiplicativo
(capítulo 13): error de actitud con su banda 3σ (eclipse sombreado)
y estimación del sesgo del giróscopo."""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

M = json.loads((REPO / "resultados/13_determinacion.json").read_text())
M = M["mekf"]
t = np.array(M["t"]) / 60
s = np.array(M["sombra"])
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.2))
a1.fill_between(t, 0, 2.6, where=s, color="0.88", step="mid",
                label="Eclipse")
a1.plot(t, M["err_deg"], color="0", lw=0.6, label="Error")
a1.plot(t, M["sig3_deg"], "--", color="0.4", label="3σ del filtro")
a1.set_ylim(0, 3.4)
a1.set_yticks([0, 0.5, 1.0, 1.5, 2.0, 2.5])
a1.set_xlabel("t (min)")
a1.set_ylabel("Error de actitud (°)")
a1.legend(frameon=False, fontsize=7, loc="upper right", ncol=3,
           handlelength=1.2, columnspacing=0.6)
estilo.coma(a1, "y", 1)
b = np.array(M["sesgo_deg_s"])
for j, ls in enumerate(["-", "--", ":"]):
    a2.plot(t[:40] * 60, b[:40, j], ls, color="0",
            label="β" + "xyz"[j])
    a2.axhline(M["sesgo_real_deg_s"][j], color="0.6", lw=0.5)
a2.set_xlabel("t (s)")
a2.set_ylabel("Sesgo estimado (°/s)")
a2.legend(frameon=False, fontsize=7, ncol=3, loc="center right",
           bbox_to_anchor=(1.0, 0.25))
estilo.coma(a2, "y", 1)
fig.tight_layout(w_pad=1.2)
estilo.guardar(fig, "13-mekf.png")
