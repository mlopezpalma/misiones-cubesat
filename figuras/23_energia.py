"""Figura 23.2: estado de carga de la batería de EJ-1 en tres órbitas
con el eclipse más largo del año y el consumo con margen de madurez
(datos INVENTADOS; rendimientos de carga 0,9 y descarga 0,95)."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import presupuestos as PR  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/23_presupuestos.json").read_text())
g, p = L["geometria"], L["potencia"]
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.2))
for carga, est, nom in ((p["consumo_madurez"], "-", "consumo previsto"),
                        (p["consumo_madurez"] * 1.5, "--",
                         "consumo + 50 %")):
    t, soc = PR.estado_carga(p["p_sol"], carga, g["periodo_s"],
                             g["f_eclipse"], 20.0, orbitas=3)
    ax.plot([x / 60 for x in t], [100 * s for s in soc], est,
            color="0", lw=0.9, label=nom)
ax.axhline(80, color="0", ls=":", lw=0.7)
ax.text(2, 81, "profundidad de descarga del 20 %", fontsize=7)
ax.set_xlabel("Tiempo (min)")
ax.set_ylabel("Estado de carga (%)")
ax.set_ylim(70, 101)
ax.legend(frameon=False, loc="lower right", fontsize=7)
fig.tight_layout()
estilo.guardar(fig, "23-energia.png")
