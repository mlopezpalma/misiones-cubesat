"""Figura 13: error de actitud de TRIAD y QUEST (Monte Carlo del
capítulo 13) con los vectores a 90° y a 20°."""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

D = json.loads((REPO / "resultados/13_determinacion.json").read_text())
fig, ax = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.2),
                       sharey=True)
et = {"triad_sol": ("--", "0.35", "TRIAD, Sol primero"),
      "triad_mag": (":", "0", "TRIAD, campo primero"),
      "quest": ("-", "0", "QUEST")}
for a, g, tit in ((ax[0], "mc90", "Vectores a 90°"),
                  (ax[1], "mc20", "Vectores a 20°")):
    for k, (ls, c, lab) in et.items():
        v = np.sort(D[g][k]["muestras"])
        a.plot(v, np.arange(1, v.size + 1) / v.size, ls, color=c,
               label=lab)
    a.set_title(tit)
    a.set_xlabel("Error de actitud (°)")
    estilo.coma(a, "y", 1)
    estilo.coma(a, "x")
ax[0].set_ylabel("Fracción de casos")
ax[1].legend(frameon=False, fontsize=7, loc="lower right")
fig.tight_layout(w_pad=1.0)
estilo.guardar(fig, "13-triad-quest.png")
