"""Figura 15: un día y medio de la máquina de estados de modos con
software en el bucle (laboratorio 15): modo y estado de carga."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import software_vuelo as SV  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/15_modos.json").read_text())
S = L["serie"]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(estilo.ANCHO_IN, 3.2),
                             sharex=True,
                             gridspec_kw={"height_ratios": [1.4, 1]})
a1.step(S["t_h"], S["modo"], where="post", color="0")
nombres = [m.replace("_", " ").capitalize().replace(
    "Estabilizacion", "Estabilización").replace("Carga util",
                                                "Carga útil")
    for m in SV.MODOS]
a1.set_yticks(range(len(SV.MODOS)), nombres)
for t, de, a, motivo in L["eventos"]:
    if motivo in ("sobrecorriente", "telecomando de salida"):
        a1.annotate(motivo, (t / 3600, SV.MODOS.index(a)),
                    xytext=(4, -9 if a == "SEGURO" else 5),
                    textcoords="offset points", fontsize=7)
a1.set_ylabel("Modo")
a2.plot(S["t_h"], [100 * x for x in S["soc"]], color="0")
for y, et in ((100 * SV.SOC_CARGA, "mín. carga útil"),
              (100 * SV.SOC_SEGURO, "modo seguro")):
    a2.axhline(y, color="0.6", lw=0.6, ls="--")
    a2.text(24.5, y + 2, et, ha="right", fontsize=7)
a2.set_ylim(20, 105)
a2.set_xlabel("Tiempo (h)")
a2.set_ylabel("Batería (%)")
fig.tight_layout(h_pad=0.6)
estilo.guardar(fig, "15-modos.png")
