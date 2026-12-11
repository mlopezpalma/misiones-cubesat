"""Figura 16.2: desplazamiento Doppler y su derivada en 437 MHz durante
pasos de 90°, 45° y 15° de elevación máxima a 500 km (Tierra sin
rotación)."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import enlace as E  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

F = 437e6
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.3))
for elm, c, ls in ((90, "0.0", "-"), (45, "0.35", "--"),
                   (15, "0.6", ":")):
    t, el, d, vr = E.paso(500.0, elm, 0.0)
    fd = E.doppler(F, vr) / 1e3
    a1.plot(t / 60, fd, color=c, ls=ls, label=f"ε máx. = {elm}°")
    a2.plot(t / 60, np.gradient(fd * 1e3, t), color=c, ls=ls)
a1.set_xlabel("Tiempo desde el máximo (min)")
a1.set_ylabel("Doppler (kHz)")
a1.set_title("Desplazamiento a 437 MHz")
a1.legend(frameon=False, fontsize=6.8)
a2.set_xlabel("Tiempo desde el máximo (min)")
a2.set_ylabel("Variación (Hz/s)")
a2.set_title("Ritmo de cambio")
for a in (a1, a2):
    estilo.coma(a, "y")
fig.tight_layout(w_pad=1.2)
estilo.guardar(fig, "16-doppler.png")
