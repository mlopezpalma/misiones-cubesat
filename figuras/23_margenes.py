"""Figura 23.1: margen de cada presupuesto de la misión EJ-1 (datos
INVENTADOS) frente al margen que se le pide."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/23_presupuestos.json").read_text())
claves = [("masa", "Masa"), ("potencia", "Potencia"),
          ("datos", "Datos"), ("memoria", "Memoria")]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.4),
                             gridspec_kw={"width_ratios": [3, 1]})
x = range(len(claves))
m = [100 * L[k]["margen"] for k, _ in claves]
q = [100 * L[k]["requerido"] for k, _ in claves]
a1.bar(x, m, color=["0.75" if v >= r else "0.25" for v, r in zip(m, q)],
       ec="0", lw=0.5)
a1.scatter(x, q, marker="_", s=300, color="0", lw=1.5,
           label="margen pedido", zorder=3)
a1.axhline(0, color="0", lw=0.6)
a1.set_xticks(list(x), [n for _, n in claves])
a1.set_ylabel("Margen disponible (%)")
a1.legend(frameon=False, loc="upper left", fontsize=7)
e = L["enlace"]
a2.bar([0], [e["margen_db"]], color="0.75", ec="0", lw=0.5)
a2.scatter([0], [e["requerido"]], marker="_", s=300, color="0", lw=1.5)
a2.set_xticks([0], ["Enlace"])
a2.set_ylabel("Margen (dB)")
a2.set_xlim(-0.8, 0.8)
estilo.coma(a2, "y")
fig.tight_layout(w_pad=1.2)
estilo.guardar(fig, "23-margenes.png")
