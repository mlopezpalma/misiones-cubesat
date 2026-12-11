"""Figura 5.2: caída de un 3U de 4 kg desde 500 km con actividad solar
baja y alta constantes y con un ciclo solar idealizado que empieza en
el mínimo o en el máximo."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import atmosfera as A  # noqa: E402
from misiones import cubesat as C  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

f = C.FORMATOS["3U"]
b = A.coef_balistico(4.0, f.superficie_m2 / 4)
casos = [
    ("alto constante", dict(escenario="alto"), "0.55", ":"),
    ("ciclo, empieza en el máximo",
     dict(f107=lambda t: A.ciclo_solar(t, 5.5)), "0.35", "-."),
    ("ciclo, empieza en el mínimo",
     dict(f107=lambda t: A.ciclo_solar(t, 0.0)), "0.2", "--"),
    ("bajo constante", dict(escenario="bajo"), "0.0", "-"),
]
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.5))
for nombre, kw, c, ls in casos:
    vida, t, hs = A.vida_orbital(500.0, b, historia=True, **kw)
    ax.plot(t, hs, color=c, ls=ls, label=f"{nombre} ({vida:.1f} años)"
            .replace(".", ","))
ax.axhline(A.H_REENTRADA, color="0.7", lw=0.6)
ax.set_xlabel("Tiempo (años)")
ax.set_ylabel("Altitud (km)")
ax.set_ylim(100, 520)
ax.legend(frameon=False, fontsize=7, loc="center right", bbox_to_anchor=(0.97, 0.42))
fig.tight_layout()
estilo.guardar(fig, "05-decaimiento.png")
