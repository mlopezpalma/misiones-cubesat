"""Figura 12: giro libre de un 6U alrededor de cada eje principal
(laboratorio 12, parte A). Componentes de ω normalizadas."""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/12_giro_libre.json").read_text())
C = L["parte_a"]["casos"]
tit = {"0": "Eje x (intermedio)", "1": "Eje y (mayor)",
       "2": "Eje z (menor)"}
est = ["-", "--", ":"]
fig, ax = plt.subplots(1, 3, figsize=(estilo.ANCHO_IN, 2.0),
                       sharey=True)
for a, k in zip(ax, ("1", "0", "2")):
    t = np.array(C[k]["t"])
    w = np.array(C[k]["w"])
    w = w / np.linalg.norm(w[0])
    for j, n in enumerate("xyz"):
        a.plot(t, w[:, j], est[j], color=estilo.GRISES[j],
               label=f"ω{n}")
    a.set_title(tit[k])
    a.set_xlabel("t (s)")
    estilo.coma(a, "y", 1)
ax[0].set_ylabel("ω / |ω₀|")
ax[0].legend(loc="lower left", frameon=False, ncol=1)
fig.tight_layout(w_pad=0.8)
estilo.guardar(fig, "12-giro-libre.png")
