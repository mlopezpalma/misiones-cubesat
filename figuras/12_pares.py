"""Figura 12: pares perturbadores máximos de un 3U frente a la
altitud (gradiente de gravedad, dipolo residual, aerodinámico con
tres niveles de actividad solar y presión de radiación)."""
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import actitud as A  # noqa: E402
from misiones import atmosfera as AT  # noqa: E402
from misiones.orbita import MU, R_T  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

I3 = A.inercia_caja(6.0, 0.100, 0.100, 0.3405)
AC, D = 0.100 * 0.3405, 0.01
h = np.arange(300, 801, 10.0)
gg = [A.par_gradiente_max(I3, x) for x in h]
mag = [0.01 * A.campo_dipolo_mod(x, True) for x in h]
srp = [A.par_solar_max(AC, D)] * len(h)


def aero(esc):
    return [A.par_aero_max(float(AT.densidad(x, esc)),
                           math.sqrt(MU * 1e9 / ((R_T + x) * 1e3)),
                           AC, D) for x in h]


fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.6))
ax.fill_between(h, aero("bajo"), aero("alto"), color="0.85",
                label="Aerodinámico (Sol bajo–alto)")
ax.plot(h, aero("medio"), color="0.4", label="Aerodinámico (medio)")
ax.plot(h, gg, color="0", label="Gradiente de gravedad")
ax.plot(h, mag, "--", color="0", label="Dipolo residual 0,01 A·m²")
ax.plot(h, srp, ":", color="0", label="Radiación solar")
ax.set_yscale("log")
ax.set_xlabel("Altitud (km)")
ax.set_ylabel("Par máximo (N·m)")
ax.legend(frameon=False, fontsize=7, loc="lower left")
fig.tight_layout()
estilo.guardar(fig, "12-pares.png")
