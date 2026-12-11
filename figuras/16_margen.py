"""Figura 16.1: margen del enlace frente a la elevación para los tres
enlaces del laboratorio (resultados/16_balance.json), y distancia
oblicua y pérdida de espacio libre en UHF a 500 km."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import enlace as E  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

L = json.loads((REPO / "resultados/16_balance.json").read_text())
el = L["elevaciones"]
nombres = {"uhf_bajada": "UHF bajada, 9,6 kbit/s",
           "vhf_subida": "VHF subida, 1,2 kbit/s",
           "s_bajada": "S bajada, 2 Mbit/s"}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.4))
for (k, r), c, ls in zip(L["enlaces"].items(), ("0.0", "0.35", "0.6"),
                         ("-", "--", ":")):
    a1.plot(el, r["margen_curva"], color=c, ls=ls, label=nombres[k])
a1.axhline(L["margen_min_db"], color="0.5", lw=0.6)
a1.text(40, L["margen_min_db"] - 4.5, "margen mínimo", fontsize=7,
        color="0.3")
a1.set_xlabel("Elevación (°)")
a1.set_ylabel("Margen (dB)")
a1.set_title("Margen del enlace a 500 km")
a1.legend(loc="upper left", frameon=False, fontsize=6.8, ncol=1, borderaxespad=0.1)
a1.set_ylim(-5, 72)
x = np.linspace(0, 90, 181)
d = E.distancia_oblicua(L["h_km"], x)
a2.plot(x, d, color="0.0")
a2.set_xlabel("Elevación (°)")
a2.set_ylabel("Distancia oblicua (km)")
a2.set_title("Geometría y pérdida a 437 MHz")
b = a2.twinx()
b.plot(x, E.perdida_espacio_libre(d, 437e6), color="0.5", ls="--")
b.set_ylabel("Pérdida de espacio libre (dB)", color="0.35")
b.spines["right"].set_visible(True)
estilo.coma(b, "y")
fig.tight_layout(w_pad=1.2)
estilo.guardar(fig, "16-margen.png")
