"""Figura 10.1: curvas I-V y P-V de una célula AZUR 3G30-Advanced
(6x12) con vidrio, con el modelo de un diodo ajustado a la hoja de
datos a cuatro temperaturas (1367 W/m², principio de vida). Los
puntos marcan el de máxima potencia."""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import energia as P  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.3))
for t, est in ((-20, ":"), (28, "-"), (60, "--"), (90, "-.")):
    d = P.ajustar_diodo(P.celula(t))
    v = np.linspace(0, d.voc(), 300)
    i = d.corriente(v)
    vm, im, pm = d.mpp()
    et = f"{t} °C".replace("-", "−")
    a1.plot(v, i, est, color="0", label=et)
    a1.plot(vm, im, "o", color="0", ms=3)
    a2.plot(v, v * i, est, color="0", label=et)
    a2.plot(vm, pm, "o", color="0", ms=3)
a1.set_xlabel("Tensión (V)")
a1.set_ylabel("Corriente (A)")
a1.set_ylim(0, 1.4)
a2.set_xlabel("Tensión (V)")
a2.set_ylabel("Potencia (W)")
a2.legend(frameon=False, loc="upper left", fontsize=7)
for a in (a1, a2):
    estilo.coma(a, "x", 1)
    estilo.coma(a, "y", 1)
fig.tight_layout(w_pad=1.5)
estilo.guardar(fig, "10-curva-iv.png")
