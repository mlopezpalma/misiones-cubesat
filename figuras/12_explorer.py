"""Figura 12: un 3U que gira alrededor de su eje largo y disipa
energía (laboratorio 12, parte B): ángulo de nutación y energía."""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

B = json.loads((REPO / "resultados/12_giro_libre.json").read_text())
B = B["parte_b"]
t = np.array(B["t"])
E = np.array(B["energia"]) / B["energia"][0]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.0))
a1.plot(t, B["nutacion_deg"], color="0")
a1.set_xlabel("t (s)")
a1.set_ylabel("Nutación (°)")
a1.set_title("Ángulo entre L y el eje largo")
a2.plot(t, E, color="0")
a2.axhline(B["E_ratio_teoria"], ls="--", color="0.5")
a2.text(t[-1], B["E_ratio_teoria"] + 0.04, "Iz/Ix (teoría)",
         ha="right", fontsize=7)
a2.set_xlabel("t (s)")
a2.set_ylabel("E / E₀")
a2.set_title("Energía de rotación")
estilo.coma(a2, "y", 1)
fig.tight_layout(w_pad=1.2)
estilo.guardar(fig, "12-explorer.png")
