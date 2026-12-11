"""Figura 1.3: resultado del laboratorio con los datos SINTÉTICOS
del repositorio: tasa de éxito en órbita por organización (Wilson
95 %) y Pareto de los subsistemas que fallaron."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/01_base_datos.json").read_text())
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.3),
                             gridspec_kw={"width_ratios": [1, 1.3]})
orgs = list(L["por_organizacion"])
for i, o in enumerate(orgs):
    t = L["por_organizacion"][o]
    lo, hi = t["ic95"]
    a1.plot([i, i], [100 * lo, 100 * hi], color="0", lw=1.2)
    a1.plot(i, 100 * t["p"], "o", color="0", ms=4)
    a1.text(i + 0.12, 100 * t["p"], f"n={t['n']}", fontsize=7,
            va="center")
a1.set_xticks(range(len(orgs)), orgs, rotation=30,
              ha="right")
a1.set_xlim(-0.5, len(orgs) - 0.3)
a1.set_ylabel("Éxito en órbita (%)")
a1.set_title("Por organización")
par = L["pareto_subsistemas"]
nombres = [p[0] for p in par]
n = [p[1] for p in par]
acum = [100 * sum(n[:i + 1]) / sum(n) for i in range(len(n))]
a2.bar(range(len(n)), n, color="0.7", ec="0", lw=0.5)
a2.set_xticks(range(len(n)), nombres, rotation=45, ha="right")
a2.set_ylabel("Fallos en órbita")
a2.set_title("Pareto de subsistemas")
b = a2.twinx()
b.plot(range(len(n)), acum, "-o", color="0", ms=3)
b.set_ylim(0, 105)
b.set_ylabel("Acumulado (%)")
b.spines["right"].set_visible(True)
fig.tight_layout(w_pad=1.2)
estilo.guardar(fig, "01-lab-sintetico.png")
