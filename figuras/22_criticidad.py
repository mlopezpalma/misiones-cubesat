"""Figura 22.3: índice de criticidad de cada tarea del ejemplo (datos
INVENTADOS): fracción de las simulaciones en que está en el camino
crítico."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(REPO / "laboratorios"))
L = json.loads((REPO / "resultados/22_proyecto.json").read_text())
ic = L["indice_criticidad"]
nombres = list(ic)
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.2))
col = ["0.2" if t in L["criticas"] else "0.75" for t in nombres]
ax.bar(nombres, [100 * ic[t] for t in nombres], color=col, ec="0",
       lw=0.4)
ax.set_ylabel("Índice de criticidad (%)")
ax.set_xlabel("Tarea (oscuras: camino crítico con duraciones probables)")
ax.set_ylim(0, 105)
fig.tight_layout()
estilo.guardar(fig, "22-criticidad.png")
