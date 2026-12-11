"""Figura 2.1: fases del ciclo de vida de ECSS-M-ST-10C Rev.1 y sus
revisiones, con el margen de masa y de potencia que pide al final de
cada fase GSFC-STD-1000 Rev. I (tabla 1.06-1)."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

FASES = [("0", "Análisis de\nla misión", ["MDR"]),
         ("A", "Viabilidad", ["PRR"]),
         ("B", "Definición\npreliminar", ["SRR", "PDR"]),
         ("C", "Definición\ndetallada", ["CDR"]),
         ("D", "Fabricación\ny pruebas", ["QR", "AR", "ORR"]),
         ("E", "Utilización", ["FRR", "LRR", "CRR", "ELR"]),
         ("F", "Retirada", ["MCR"])]
# GSFC-STD-1000 Rev. I, tabla 1.06-1 (Pre-A ... D); E y F no aplican
MASA = ["> 15 %", "> 15 %", "> 10 %", "> 5 %", "0", "", ""]
POT = ["> 25 %", "> 20 %", "> 15 %", "> 10 %", "> 5 %", "", ""]

fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.3))
w = 1.0
for k, (f, nom, revs) in enumerate(FASES):
    x = k * w
    ax.add_patch(FancyBboxPatch((x + 0.04, 1.55), w - 0.08, 0.9,
                                boxstyle="round,pad=0.01",
                                fc=estilo.GRISES[3] if k % 2 else "0.9",
                                ec="0", lw=0.5))
    ax.text(x + w / 2, 2.0, f"Fase\n{f}", ha="center", va="center",
            fontsize=8, weight="bold")
    for j, rv in enumerate(revs):
        ax.plot(x + w - 0.08, 1.45 - 0.22 * j, marker="v", ms=3,
                color="0")
        ax.text(x + w - 0.16, 1.45 - 0.22 * j, rv, ha="right",
                va="center", fontsize=7)
    ax.text(x + w / 2, 0.35, MASA[k], ha="center", fontsize=7)
    ax.text(x + w / 2, 0.05, POT[k], ha="center", fontsize=7)
ax.text(-0.05, 0.35, "masa", ha="right", fontsize=7)
ax.text(-0.05, 0.05, "potencia", ha="right", fontsize=7)
ax.text(-0.05, 0.75, "Margen al\nfinal de fase:", ha="right",
        fontsize=7)
ax.set_xlim(-0.9, 7 * w)
ax.set_ylim(-0.1, 2.55)
ax.axis("off")
fig.tight_layout()
estilo.guardar(fig, "02-ciclo-vida.png")
