"""Figura 22.2: matriz de riesgos del ejemplo (datos INVENTADOS):
cada riesgo antes (círculo) y después de su mitigación (cuadrado)."""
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
fig, ax = plt.subplots(figsize=(3.4, 3.0))
p, i = np.meshgrid(np.arange(1, 6), np.arange(1, 6))
idx = p * i
tono = np.where(idx >= 15, 0.55, np.where(idx >= 6, 0.8, 0.95))
ax.imshow(tono, origin="lower", extent=(0.5, 5.5, 0.5, 5.5),
          cmap="gray", vmin=0, vmax=1)
desv = {"R1": (-0.18, 0.12), "R5": (0.18, -0.12), "R2": (0, 0),
        "R3": (0, 0), "R4": (0, 0), "R6": (0, -0.2)}
for k, v in L["riesgos"].items():
    dx, dy = desv[k]
    (pa, ia), (pd, idd) = v["pi"], v["pi_desp"]
    ax.annotate("", xy=(idd + dx, pd + dy), xytext=(ia + dx, pa + dy),
                arrowprops={"arrowstyle": "->", "lw": 0.6})
    ax.plot(ia + dx, pa + dy, "o", color="0", ms=3)
    ax.plot(idd + dx, pd + dy, "s", color="0", ms=3, mfc="white")
    ax.text(ia + dx + 0.1, pa + dy + 0.12, k, fontsize=7)
ax.set_xlabel("Impacto (1–5)")
ax.set_ylabel("Probabilidad (1–5)")
ax.set_xticks(range(1, 6))
ax.set_yticks(range(1, 6))
for s in ax.spines.values():
    s.set_visible(True)
fig.tight_layout()
estilo.guardar(fig, "22-riesgos.png")
