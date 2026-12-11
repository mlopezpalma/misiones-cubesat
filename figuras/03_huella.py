"""Figura 3.1: por qué la radio de un satélite es internacional.
Izquierda, diámetro del círculo de visibilidad en función de la
altitud (Tierra esférica). Derecha, densidad de flujo de potencia en
tierra de un emisor de 1 W isótropo a 500 km según la elevación."""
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
hs = np.linspace(300, 1000, 71)
for el, c, ls in ((0, "0", "-"), (10, "0.45", "--")):
    a1.plot(hs, [2 * O.angulo_central_max(h, el) * O.R_T / 1e3
                 for h in hs], color=c, ls=ls,
            label=f"elevación ≥ {el}°")
a1.set_xlabel("Altitud (km)")
a1.set_ylabel("Diámetro visible (miles de km)")
a1.set_ylim(0, 7)
a1.legend(frameon=False, loc="lower right")
estilo.coma(a1, "y")

els = np.linspace(0, 90, 91)
dfp = [10 * math.log10(1 / (4 * math.pi
                            * (O.distancia_oblicua(500, e) * 1e3) ** 2))
       for e in els]
a2.plot(els, dfp, color="0")
a2.set_xlabel("Elevación (°)")
a2.set_ylabel("DFP de 1 W isótropo (dB(W/m²))")
a2.set_xticks([0, 30, 60, 90])
estilo.coma(a2, "y")
fig.tight_layout(w_pad=1.5)
estilo.guardar(fig, "03-huella.png")
