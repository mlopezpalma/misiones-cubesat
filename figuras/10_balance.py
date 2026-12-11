"""Figura 10.3: estado de carga de la batería durante un día (15
órbitas a 500 km) para cuatro escenarios del laboratorio 10:
apuntado al Sol con el plan nominal y con imágenes nocturnas, y
girando al azar en modo nominal y en modo seguro."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/10_balance_energia.json").read_text())
esc = L["escenarios"]
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.3))
sel = [(0, "-", "apuntado, nominal"), (2, "--", "apuntado, nocturno"),
       (3, "-.", "girando, nominal"), (4, ":", "girando, modo seguro")]
for i, est, nom in sel:
    e = esc[i]
    ax.plot(e["t_h"], [100 * s for s in e["soc"]], est, color="0",
            label=nom)
ax.set_xlabel("Tiempo (h)")
ax.set_ylabel("Estado de carga (%)")
ax.set_ylim(40, 102)
ax.legend(frameon=False, loc="lower left", fontsize=7, ncol=2)
fig.tight_layout()
estilo.guardar(fig, "10-balance.png")
