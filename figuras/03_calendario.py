"""Figura 3.2: calendario regulatorio de una misión de ejemplo
(fechas inventadas): lanzamiento, notificación de la Res. 32, fin de
la validez de las frecuencias, fin de misión y plazos de reentrada
de 5 años (FCC, ESA) y 25 años (IADC). Eje de tiempo logarítmico."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

# años desde el lanzamiento (misión de 2 años)
HITOS = [(2 / 12, "notificación a la UIT\n(≤ 2 meses, Res. 32)"),
         (2, "fin de misión"),
         (3, "fin de la validez de las\nfrecuencias (Res. 32)"),
         (2 + 5, "reentrada: 5 años\n(FCC, ESA)"),
         (2 + 25, "reentrada: 25 años\n(IADC)")]
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 1.9))
ax.set_xscale("log")
ax.set_xlim(0.08, 40)
ax.set_ylim(-1.2, 1.4)
ax.axhline(0, color="0", lw=0.8)
for k, (t, txt) in enumerate(HITOS):
    y = 0.75 if k % 2 == 0 else -0.75
    ax.plot([t, t], [0, y * 0.75], color="0.4", lw=0.6)
    ax.plot(t, 0, "o", ms=3.5, color="0")
    ax.text(t, y, txt, ha="center", va="center", fontsize=7)
ax.axvspan(0.08, 2, color="0.9", lw=0)
ax.text(0.3, -0.12, "operación", fontsize=7, va="top")
ax.set_yticks([])
ax.spines["left"].set_visible(False)
ax.set_xticks([0.1, 1, 10])
ax.set_xticklabels(["0,1", "1", "10"])
ax.set_xlabel("Años desde el lanzamiento (escala logarítmica)")
fig.tight_layout()
estilo.guardar(fig, "03-calendario.png")
