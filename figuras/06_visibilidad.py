"""Figura 6.1: visibilidad desde una estación terrena frente a la
altitud de una órbita circular. Izquierda, radio del círculo de
visibilidad sobre la superficie; derecha, duración del paso cenital
(sin rotación terrestre), para elevaciones mínimas de 0°, 10° y 20°."""
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import geometria as G  # noqa: E402
from misiones import orbita as O  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

h = np.linspace(300, 1000, 141)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.3))
for el, c, ls in ((0, "0.0", "-"), (10, "0.35", "--"), (20, "0.6", ":")):
    radio = [math.radians(G.angulo_central(x, el)) * O.R_T for x in h]
    dur = [G.duracion_paso(x, el, 90) / 60 for x in h]
    a1.plot(h, radio, color=c, ls=ls, label=f"ε mín. = {el}°")
    a2.plot(h, dur, color=c, ls=ls)
a1.set_xlabel("Altitud (km)")
a1.set_ylabel("Radio de visibilidad (km)")
a1.set_title("Círculo de visibilidad")
a2.set_xlabel("Altitud (km)")
a2.set_ylabel("Paso cenital (min)")
a2.set_title("Duración máxima de un paso")
a1.legend(frameon=False)
for a in (a1, a2):
    a.axvline(500, color="0.8", lw=0.6)
estilo.coma(a2, "y")
fig.tight_layout(w_pad=1.5)
estilo.guardar(fig, "06-visibilidad.png")
