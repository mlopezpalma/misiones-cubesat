"""Figura 23.3: sensibilidad de dos presupuestos de EJ-1 (datos
INVENTADOS). Izquierda: margen de potencia frente a la degradación de
las células al final de la vida. Derecha: margen de datos frente a las
imágenes diarias."""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/23_presupuestos.json").read_text())
M = json.loads((REPO / "datos/23_mision_ejemplo.json").read_text())
p, g, d = L["potencia"], L["geometria"], L["datos"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.3))
deg = np.linspace(0.6, 1.0, 41)
p0 = p["p_sol"] / M["paneles"]["degradacion_fin_vida"]
marg = 100 * (p0 * deg * (1 - g["f_eclipse"]) / p["consumo_madurez"] - 1)
a1.plot(deg, marg, color="0")
a1.axhline(20, color="0", ls="--", lw=0.7)
a1.axvline(M["paneles"]["degradacion_fin_vida"], color="0.6", lw=0.7)
a1.set_xlabel("Factor de degradación")
a1.set_ylabel("Margen de potencia (%)")
estilo.coma(a1, "x", 2)
n = np.arange(1, 6)
gen = M["datos"]["hk_b_dia"] + M["datos"]["img_b"] * n
a2.bar(n, 100 * (d["capacidad"] / gen - 1), color="0.75", ec="0",
       lw=0.5)
a2.axhline(20, color="0", ls="--", lw=0.7)
a2.set_xlabel("Imágenes al día")
a2.set_ylabel("Margen de datos (%)")
fig.tight_layout(w_pad=1.2)
estilo.guardar(fig, "23-sensibilidad.png")
