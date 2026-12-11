"""Figura 18.3: recepción de AIS y ADS-B desde 500 km. Probabilidad de
que un mensaje no choque (ALOHA sin ranuras) frente al número de
emisores en la huella, y probabilidad de oír al menos una vez a un
barco durante un paso de 10 minutos."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import carga_util as C  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

n = np.logspace(1, 5, 120)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.3))
for per, c, ls in ((10.0, "0.0", "-"), (180.0, "0.5", "--")):
    p = [C.aloha_exito(x, 256 / 9600, per) for x in n]
    a1.semilogx(n, p, color=c, ls=ls, label=f"AIS, cada {per:g} s")
    a2.semilogx(n, [C.deteccion_en_paso(q, 600, per) for q in p],
                color=c, ls=ls)
a1.semilogx(n, [C.aloha_exito(x, 120e-6, 0.5) for x in n], color="0.7",
            ls=":", label="ADS-B, cada 0,5 s")
a1.set_xlabel("Emisores en la huella")
a1.set_ylabel("Mensaje sin colisión")
a1.set_title("Colisiones (ALOHA)")
a1.legend(frameon=False, fontsize=6.5, loc="lower left")
a2.set_xlabel("Barcos en la huella")
a2.set_ylabel("Barco oído en 10 min")
a2.set_title("Detección en un paso")
for a in (a1, a2):
    estilo.coma(a, "y")
fig.tight_layout(w_pad=1.0)
estilo.guardar(fig, "18-ais.png")
