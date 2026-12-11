"""Figura 4.2: la regresión nodal de J₂. Izquierda, deriva del nodo
frente a la inclinación a 400, 500 y 800 km, con la del Sol
(heliosíncrona) y la ISS. Derecha, inclinación heliosíncrona frente a
la altitud."""
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import orbita as O  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.4))
inc = np.linspace(0, 180, 361)
for h, c, ls in ((400, "0.0", "-"), (500, "0.35", "--"),
                 (800, "0.6", "-.")):
    d = [O.grados_por_dia(O.tasas_j2(O.R_T + h, 0, math.radians(x))[0])
         for x in inc]
    a1.plot(inc, d, color=c, ls=ls, label=f"{h} km")
sol = O.grados_por_dia(O.OMEGA_SOL)
a1.axhline(sol, color="0.5", lw=0.6, ls=":")
a1.text(3, sol + 0.4, "Sol: +0,9856 °/día", fontsize=7)
a1.axhline(0, color="0.8", lw=0.5)
d_iss = O.grados_por_dia(O.tasas_j2(O.R_T + 420, 0,
                                    math.radians(51.63))[0])
a1.plot([51.63], [d_iss], "o", ms=3.5, color="0")
a1.annotate("ISS", (51.63, d_iss), (62, d_iss - 1.6), fontsize=7)
a1.set_xlabel("Inclinación (°)")
a1.set_ylabel("dΩ/dt (°/día)")
a1.set_xlim(0, 180)
a1.set_xticks([0, 30, 60, 90, 120, 150, 180])
a1.legend(frameon=False, loc="lower right")
estilo.coma(a1, "y")

hs = np.linspace(200, 1200, 101)
a2.plot(hs, [math.degrees(O.inclinacion_heliosincrona(h)) for h in hs],
        color="0")
a2.set_xlabel("Altitud (km)")
a2.set_ylabel("Inclinación heliosíncrona (°)")
estilo.coma(a2, "y", 1)
fig.tight_layout(w_pad=1.5)
estilo.guardar(fig, "04-heliosincrona.png")
