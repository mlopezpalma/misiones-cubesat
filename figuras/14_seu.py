"""Figura 14: palabras con error doble (no corregible por SECDED) por
año en 520 KB de SRAM con palabras de 39 bits, frente al intervalo de
depuración, para dos tasas de inversión supuestas."""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import computador as C  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

N = 520 * 1024 * 8 // 32
t_dias = np.logspace(np.log10(1 / 1440), np.log10(365.25), 80)
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.5))
for lam, ls, et in ((1e-6, "-", "λ = 10⁻⁶ por bit y día"),
                    (1e-7, "--", "λ = 10⁻⁷ por bit y día")):
    y = [C.errores_no_corregibles_anio(N, 39, lam, t) for t in t_dias]
    ax.loglog(t_dias * 24, y, ls, color="0", label=et)
for x, et in ((1 / 60, "1 min"), (1, "1 h"), (24, "1 día"),
              (24 * 30, "30 días")):
    ax.axvline(x, color="0.8", lw=0.5)
    ax.text(x * 1.15, 1e-6, et, fontsize=7, rotation=90, va="bottom")
ax.axhline(1, color="0.5", lw=0.5, ls=":")
ax.set_xlabel("Intervalo de depuración (h)")
ax.set_ylabel("Errores dobles por año")
ax.legend(frameon=False, fontsize=7, loc="upper left")
fig.tight_layout()
estilo.guardar(fig, "14-seu.png")
