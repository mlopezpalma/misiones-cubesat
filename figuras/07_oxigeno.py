"""Figura 7.1: oxígeno atómico en órbita baja. Izquierda: densidad
numérica de O (NRLMSIS 2.1, media global) con actividad solar baja y
alta. Derecha: espesor de Kapton H erosionado en un año en una cara
que mira siempre hacia delante (rendimiento 3,0·10⁻²⁴ cm³/átomo)."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import atmosfera as A  # noqa: E402
from misiones import entorno as E  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

h = np.arange(250, 801, 10.0)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.5),
                             sharey=True)
for k, c, ls, et in (("bajo", "0", "-", "baja"),
                     ("alto", "0.5", "--", "alta")):
    a1.semilogx(A.oxigeno(h, k), h, color=c, ls=ls,
                label=f"actividad {et}")
    er = [E.erosion_um(E.fluencia_anual(x, k)) for x in h]
    a2.semilogx(er, h, color=c, ls=ls)
a2.axvline(25, color="0.6", lw=0.6, ls=":")
a2.text(27, 760, "lámina de 25 µm", fontsize=7, color="0.3")
a1.set_xlabel("Oxígeno atómico (átomos/m³)")
a1.set_ylabel("Altitud (km)")
a1.legend(frameon=False, fontsize=7)
a2.set_xlabel("Kapton erosionado en un año (µm)")
estilo.coma(a2, "x")
fig.tight_layout(w_pad=1.0)
estilo.guardar(fig, "07-oxigeno.png")
