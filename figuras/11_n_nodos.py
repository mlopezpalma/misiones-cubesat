"""Figura 11.2: modelo de 8 nodos del 3U en el caso frío (β = 0), en
la última de 12 órbitas: temperatura de la cara al cénit, de la
electrónica y de la batería con y sin calentador. La banda gris es el
eclipse."""
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones.orbita import R_T  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/11_modelo_termico.json").read_text())
fr, sc = L["n_nodos"]["frio"], L["n_nodos"]["frio_sin_cal"]
t = [x / 60 for x in fr["t_min"]]
idx = {n: i for i, n in enumerate(fr["nodos"])}
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.5))
t_orb = t[-1] + t[1] - t[0]
x = math.sqrt(1 - (R_T / (R_T + 500.0)) ** 2)
u0 = math.acos(-x)          # entrada en la sombra (β = 0)
ax.axvspan(t_orb * u0 / (2 * math.pi), t_orb * (1 - u0 / (2 * math.pi)),
           color="0.9", zorder=0)
for d, nodo, est, et in ((fr, "cenit", "-", "cara al cénit"),
                         (fr, "electronica", "--", "electrónica"),
                         (fr, "bateria", "-", "batería con calentador"),
                         (sc, "bateria", ":", "batería sin calentador")):
    y = [fila[idx[nodo]] for fila in d["serie"]]
    lw = 1.6 if nodo == "bateria" and d is fr else 1.0
    ax.plot(t, y, est, color="0" if nodo != "electronica" else "0.4",
            lw=lw, label=et)
ax.axhline(0, color="0.5", lw=0.5)
ax.set_xlabel("Tiempo desde el mediodía orbital (min)")
ax.set_ylabel("Temperatura (°C)")
ax.legend(frameon=False, fontsize=7, loc="lower left", ncol=2)
ax.set_ylim(-60, 25)
fig.tight_layout()
estilo.guardar(fig, "11-n-nodos.png")
