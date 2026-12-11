"""Figura 18.1: resolución de una cámara en órbita. Izquierda, GSD
frente a la focal (píxel de 5 µm) a 400, 500 y 600 km, con el radio
del disco de Airy a 500 km para aperturas de 50 y 90 mm. Derecha,
radio de Airy frente a la apertura con una focal de 500 mm
(cociente radio/GSD = 1,22·Q)."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import carga_util as C  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

f = np.linspace(100, 1500, 141)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.4))
for h, c, ls in ((400, "0.0", "-"), (500, "0.35", "--"),
                 (600, "0.6", ":")):
    a1.plot(f, C.gsd(h, 5.0, f), color=c, ls=ls, label=f"{h} km")
for d, ls in ((50, "-."), (90, (0, (1, 1)))):
    a1.axhline(C.airy_suelo(500, 0.65, d), color="0.5", ls=ls, lw=0.7)
    a1.text(1480, C.airy_suelo(500, 0.65, d) + 0.4,
            f"Airy, D = {d} mm", ha="right", fontsize=6.8, color="0.3")
a1.set_xlabel("Focal (mm)")
a1.set_ylabel("GSD (m)")
a1.set_ylim(0, 26)
a1.set_title("GSD y difracción (λ = 0,65 µm)")
a1.legend(frameon=False, fontsize=6.8)
dd = np.linspace(30, 130, 101)
a2.plot(dd, C.airy_suelo(500, 0.65, dd), color="0.0",
        label="radio de Airy")
a2.axhline(5.0, color="0.5", ls="--", lw=0.8, label="GSD = 5 m")
a2.set_xlabel("Diámetro de la apertura (mm)")
a2.set_ylabel("Tamaño en el suelo (m)")
a2.set_title("Focal 500 mm a 500 km")
a2.legend(frameon=False, fontsize=6.8)
fig.tight_layout(w_pad=1.0)
estilo.guardar(fig, "18-gsd.png")
