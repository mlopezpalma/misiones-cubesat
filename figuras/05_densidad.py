"""Figura 5.1: densidad media global de NRLMSIS 2.1 frente a la
altitud con actividad solar baja, media y alta (izquierda), y altura
de escala local H = −dh/d(ln ρ) (derecha)."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import atmosfera as A  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

h = np.arange(150, 1001, 5.0)
estilos = {"bajo": ("0.0", "-"), "medio": ("0.35", "--"),
           "alto": ("0.55", ":")}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.6),
                             sharey=True)
for k, (c, ls) in estilos.items():
    f107 = A.ESCENARIOS[k]
    a1.semilogx(A.densidad(h, k), h, color=c, ls=ls,
                label=f"{k}: F10.7 = {f107:.0f} sfu")
    hh = np.arange(160, 991, 10.0)
    a2.plot([A.altura_escala(x, k) for x in hh], hh, color=c, ls=ls)
a1.set_xlabel("Densidad (kg/m³)")
a1.set_ylabel("Altitud (km)")
a1.legend(frameon=False, loc="lower left", fontsize=7)
a1.set_title("Densidad media global")
a2.set_xlabel("Altura de escala H (km)")
a2.set_title("H = −dh/d(ln ρ)")
fig.tight_layout(w_pad=1.0)
estilo.guardar(fig, "05-densidad.png")
