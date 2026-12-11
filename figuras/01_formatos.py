"""Figura 1.1: los formatos CubeSat y el PocketQube 1P a escala,
vistos de frente (eje Z vertical), con su masa máxima típica."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figuras import estilo  # noqa: E402
from misiones.cubesat import FORMATOS, POCKETQUBE_1P  # noqa: E402
from misiones.formato import es  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.5))
x0 = 0.0
piezas = [POCKETQUBE_1P] + list(FORMATOS.values())
for f in piezas:
    ancho, alto = max(f.x_mm, f.y_mm), f.z_mm
    gris = "0.55" if f.nombre == "1P" else "0.85"
    ax.add_patch(Rectangle((x0, 0), ancho, alto, fc=gris, ec="0.0",
                           lw=0.6))
    # una línea fina en cada U para ver las unidades apiladas
    if f.nombre not in ("1P",):
        for k in range(1, int(alto // 113.5) + 1):
            if k * 113.5 < alto - 5:
                ax.plot([x0, x0 + ancho], [k * 113.5] * 2,
                        color="0.5", lw=0.4, ls=":")
    nombre = f.nombre.replace(".", ",")
    ax.text(x0 + ancho / 2, alto + 12, nombre, ha="center",
            va="bottom", fontsize=8, weight="bold")
    ax.text(x0 + ancho / 2, -12, es(f.masa_max_kg,
            2 if f.masa_max_kg < 1 else 0) + " kg",
            ha="center", va="top", fontsize=7.5)
    x0 += ancho + (60 if f.nombre == "1P" else 30)
ax.plot([0, 100], [-60, -60], color="0", lw=1.2)
ax.text(50, -68, "100 mm", ha="center", va="top", fontsize=7.5)
ax.set_xlim(-10, x0)
ax.set_ylim(-95, 420)
ax.set_aspect("equal")
ax.axis("off")
estilo.guardar(fig, "01-formatos.png")
