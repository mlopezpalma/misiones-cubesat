"""Figura 19.2: Δv por año para mantener la altitud de un 3U de 4 kg
que gira al azar (área media de Cauchy), con los tres escenarios de
actividad solar de NRLMSIS 2.1 del capítulo 5."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import atmosfera as A  # noqa: E402
from misiones import cubesat as C  # noqa: E402
from misiones import propulsion as P  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

b = A.coef_balistico(4.0, C.FORMATOS["3U"].superficie_m2 / 4)
h = np.linspace(300, 700, 81)
fig, a = plt.subplots(figsize=(estilo.ANCHO_IN * 0.66, 2.4))
for esc, c, ls, et in (("bajo", "0.6", ":", "baja"),
                       ("medio", "0.35", "--", "media"),
                       ("alto", "0.0", "-", "alta")):
    a.semilogy(h, [P.dv_arrastre_anual(x, b, esc) for x in h], color=c,
               ls=ls, label=f"actividad solar {et}")
a.set_xlabel("Altitud (km)")
a.set_ylabel("Δv por año (m/s)")
a.legend(frameon=False, fontsize=6.8)
fig.tight_layout()
estilo.guardar(fig, "19-arrastre.png")
