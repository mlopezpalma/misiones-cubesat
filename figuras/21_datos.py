"""Figura 21.1: datos generados y descargados en diez días con una
estación en la UPC (órbita y enlace SUPUESTOS del laboratorio 21)."""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/21_operaciones.json").read_text())
pl = L["plan"]
cap = np.array(pl["cap_dia_b"]) / 1e6
dias = np.arange(1, len(cap) + 1)
gen = np.full(len(cap), pl["gen_dia_b"] / 1e6)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.3))
a1.bar(dias, cap, color="0.75", ec="0", lw=0.5, label="se puede bajar")
a1.axhline(gen[0], color="0", ls="--", lw=0.9, label="se genera")
a1.set_xlabel("Día")
a1.set_xticks(range(0, 11, 2))
a1.set_ylabel("MB por día")
a1.set_ylim(0, 2.6)
a1.legend(frameon=False, loc="upper right", fontsize=7)
estilo.coma(a1, "y", 1)
a2.plot(dias, np.cumsum(gen), "k--", lw=0.9, label="generado")
a2.plot(dias, np.cumsum(cap), "k-", lw=0.9, label="descargado")
a2.fill_between(dias, np.cumsum(cap), np.cumsum(gen), color="0.85")
a2.text(6.2, 8.2, "cola a bordo", fontsize=7)
a2.set_xlabel("Día")
a2.set_xticks(range(0, 11, 2))
a2.set_ylabel("MB acumulados")
a2.legend(frameon=False, loc="upper left", fontsize=7)
fig.tight_layout(w_pad=1.2)
estilo.guardar(fig, "21-datos.png")
