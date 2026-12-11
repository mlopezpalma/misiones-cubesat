"""Figura 13: estabilización tras la separación con B-dot
(laboratorio 13): |ω| frente al tiempo con tres ganancias y un
magnetopar débil; la línea de puntos es 2n."""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

B = json.loads((REPO / "resultados/13_bdot.json").read_text())
C = B["casos"]
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.5))
est = {"base": ("-", "0", "k = 1·10⁵ (base)"),
       "k_baja": ("--", "0.35", "k = 2·10⁴"),
       "k_alta": (":", "0", "k = 5·10⁵"),
       "m_debil": ("-.", "0.55", "base, m máx = 0,05 A·m²")}
for k, (ls, c, et) in est.items():
    t = np.array(C[k]["t"]) / B["t_orbita_s"]
    ax.plot(t, C[k]["w_deg_s"], ls, color=c, label=et)
ax.axhline(B["dos_n_deg_s"], color="0.5", lw=0.6, ls=":")
ax.text(3.95, B["dos_n_deg_s"] * 1.15, "2n", ha="right", fontsize=7)
ax.set_yscale("log")
ax.set_xlabel("Tiempo (órbitas)")
ax.set_ylabel("|ω| (°/s)")
estilo.coma(ax, "x", 1)
from matplotlib.ticker import FuncFormatter  # noqa: E402
ax.yaxis.set_major_formatter(FuncFormatter(
    lambda v, _: f"{v:g}".replace(".", ",")))
ax.legend(frameon=False, fontsize=7)
fig.tight_layout()
estilo.guardar(fig, "13-bdot.png")
