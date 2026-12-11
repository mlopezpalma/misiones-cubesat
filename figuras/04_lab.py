"""Figura 4.4: error de posición de tres modelos frente a la efeméride
publicada de la NASA (resultados/04_propagar_iss.json, datos reales)."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/04_propagar_iss.json").read_text())
s = L["serie"]
t = [f["dias"] for f in s]
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.5))
for k, c, ls in (("Kepler", "0.6", "-."), ("Kepler+J2", "0.35", "--"),
                 ("SGP4", "0.0", "-")):
    ax.plot(t, [max(f[k], 1e-3) for f in s], color=c, ls=ls, label=k)
ax.set_yscale("log")
ax.set_ylim(0.05, 5000)
ax.axvline(0, color="0.8", lw=0.6)
ax.text(0.05, 0.07, "época del OMM", fontsize=7)
ax.set_xlabel("Tiempo desde la época del OMM (días)")
ax.set_ylabel("Distancia a la efeméride (km)")
ax.legend(frameon=False, loc="upper center", ncol=3,
          bbox_to_anchor=(0.5, 1.13))
estilo.coma(ax, "x")
from matplotlib.ticker import FuncFormatter  # noqa: E402
ax.yaxis.set_major_formatter(FuncFormatter(
    lambda v, _: f"{v:g}".replace(".", ",")))
fig.tight_layout()
estilo.guardar(fig, "04-lab-errores.png")
