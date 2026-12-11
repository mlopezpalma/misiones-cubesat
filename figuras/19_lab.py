"""Figura 19.3: el presupuesto de Δv del laboratorio
(resultados/19_presupuesto_dv.json) por partidas y escenarios, y la
masa de propulsante de cada tecnología."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

L = json.loads((REPO / "resultados/19_presupuesto_dv.json").read_text())
esc = list(L["escenarios"])
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.4))
base = np.zeros(len(esc))
for k, c, et in (("mantenimiento", "0.2", "mantenimiento"),
                 ("evasion", "0.55", "evasión"),
                 ("desorbitado", "0.8", "desorbitado")):
    v = np.array([L["escenarios"][e][k] for e in esc])
    a1.bar(esc, v, bottom=base, color=c, ec="0", lw=0.4, label=et)
    base += v
a1.set_ylabel("Δv sin margen (m/s)")
a1.set_title("Presupuesto de Δv")
a1.legend(frameon=False, fontsize=6.5)
tec = list(L["escenarios"]["medio"]["propulsores"])
x = np.arange(len(tec))
for i, (e, c) in enumerate(zip(esc, ("0.8", "0.5", "0.2"))):
    m = [L["escenarios"][e]["propulsores"][t]["masa_kg"] * 1e3
         for t in tec]
    a2.bar(x + (i - 1) * 0.27, m, 0.27, color=c, ec="0", lw=0.4,
           label=e)
a2.set_xticks(x, ["gas frío", "verde", "electro-\nspray"])
a2.set_ylabel("Propulsante (g)")
a2.set_title("Con el margen del 25 %")
a2.legend(frameon=False, fontsize=6.5, title="escenario",
          title_fontsize=6.5)
fig.tight_layout(w_pad=1.0)
estilo.guardar(fig, "19-lab.png")
