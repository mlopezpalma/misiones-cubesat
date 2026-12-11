"""Figura 19.1: la ecuación del cohete. Fracción de la masa inicial
que hay que gastar en propulsante frente al Δv, para impulsos
específicos típicos de gas frío, monopropulsante y electrospray."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import propulsion as P  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

dv = np.linspace(0, 500, 201)
fig, a = plt.subplots(figsize=(estilo.ANCHO_IN * 0.66, 2.4))
for isp, c, ls, et in ((68.0, "0.0", "-", "gas frío, 68 s"),
                       (231.0, "0.35", "--", "monopropulsante, 231 s"),
                       (1500.0, "0.6", ":", "electrospray, 1500 s")):
    a.plot(dv, [100 * P.masa_propulsante(x, isp, 1.0) for x in dv],
           color=c, ls=ls, label=et)
a.set_xlabel("Δv (m/s)")
a.set_ylabel("Propulsante (% de la masa)")
a.legend(frameon=False, fontsize=6.8)
fig.tight_layout()
estilo.guardar(fig, "19-cohete.png")
