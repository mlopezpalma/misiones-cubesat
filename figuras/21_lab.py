"""Figura 21.3: dos casos del simulador de operaciones (telemetría
SINTÉTICA). Izquierda, tensión mínima diaria de la batería que pierde
capacidad, con la recta de la ventana que la detecta. Derecha, memoria
ocupada y reinicios en el caso «memoria» (como LightSail)."""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import operaciones as P  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.4))
for esc, est in (("nominal", "o"), ("bateria", "s")):
    d = P.telemetria(10, esc, np.random.default_rng(2026))
    dia = (d["t_s"] // 86400).astype(int)
    v = [d["v_bat"][dia == k].min() for k in range(10)]
    a1.plot(range(10), v, est, color="0" if esc == "bateria" else "0.6",
            ms=3, label=esc.replace("bateria", "batería"))
    if esc == "bateria":
        a, b, _ = P.tendencia([2, 3, 4], v[2:5])
        x = np.array([2, 11])
        a1.plot(x, a + b * x, "k--", lw=0.7)
a1.axhline(7.8, color="0", ls=":", lw=0.7)
a1.text(0, 7.81, "límite 7,8 V", fontsize=7)
a1.set_xlabel("Día")
a1.set_xticks(range(0, 11, 2))
a1.set_ylabel("Tensión mínima (V)")
a1.set_ylim(7.5, 8.15)
estilo.coma(a1, "y", 1)
a1.legend(frameon=False, loc="lower left", fontsize=7)
d = P.telemetria(10, "memoria", np.random.default_rng(2026))
a2.plot(d["t_s"] / 86400, d["mem_pc"], color="0", lw=0.8)
a2.axhline(90, color="0", ls=":", lw=0.7)
for i in P.reinicios(d["uptime_s"]):
    a2.axvline(d["t_s"][i] / 86400, color="0.6", lw=0.6)
a2.set_xlabel("Día")
a2.set_xticks(range(0, 11, 2))
a2.set_ylabel("Memoria ocupada (%)")
a2.set_title("Reinicios (gris)", fontsize=7.5)
fig.tight_layout(w_pad=1.2)
estilo.guardar(fig, "21-lab.png")
