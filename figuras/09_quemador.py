"""Figura 9.3: quemador de hilo como un nodo térmico
(C·dT/dt = P − G·ΔT), con los valores de ejemplo del capítulo:
temperatura frente al tiempo para tres potencias y la banda de fusión
del Dyneema (144–152 °C)."""
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

C, G, T0 = 0.02, 0.004, -20.0
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN * 0.62, 2.3))
t = [i * 0.1 for i in range(301)]
for p, est in ((2.0, "-"), (1.0, "--"), (0.5, ":")):
    temp = [T0 + p / G * (1 - math.exp(-G * x / C)) for x in t]
    ax.plot(t, temp, est, color="0",
            label=f"{p:g} W".replace(".", ","))
ax.axhspan(144, 152, color="0.8")
ax.text(29.5, 156, "fusión", fontsize=7, ha="right")
ax.set_xlabel("Tiempo (s)")
ax.set_ylabel("Temperatura (°C)")
ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(1, 0.86))
fig.tight_layout()
estilo.guardar(fig, "09-quemador.png")
