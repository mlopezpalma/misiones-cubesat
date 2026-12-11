"""Figura 11.3: factor de vista de una placa plana (una cara) a la
Tierra frente al ángulo entre su normal y el nadir, a 500 km y a
2000 km, calculado por cuadratura; la línea de puntos es el valor
medio de un elemento orientado al azar a 500 km, (1 − cos ρ)/2."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import termico as T  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

psi = list(range(0, 181, 5))
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN * 0.7, 2.3))
for h, est in ((500.0, "-"), (2000.0, "--")):
    ax.plot(psi, [T.f_placa_tierra(h, p, 150) for p in psi], est,
            color="0", label=f"{h:.0f} km")
ax.axhline(T.f_medio_tierra(500.0), ls=":", color="0.4")
ax.set_xlabel("Ángulo entre la normal y el nadir (°)")
ax.set_ylabel("Factor de vista a la Tierra")
ax.set_xticks([0, 45, 90, 135, 180])
estilo.coma(ax, "y", 1)
ax.legend(frameon=False)
fig.tight_layout()
estilo.guardar(fig, "11-vista.png")
