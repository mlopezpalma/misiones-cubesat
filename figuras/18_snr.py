"""Figura 18.2: SNR de un píxel frente a la reflectancia de la escena
para la cámara del laboratorio (resultados/18_camara.json), con el
tiempo de integración sin arrastre y con el ajustado para no saturar."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import carga_util as C  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

L = json.loads((REPO / "resultados/18_camara.json").read_text())
m, d = L["mision"], L["detector"]
rho = np.linspace(0.02, 0.8, 80)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.4))
for op, c in zip(L["opciones"], ("0.6", "0.35", "0.0")):
    for t, ls, et in ((L["t_int_s"], "-", "sin arrastre"),
                      (op["t_ajuste_s"], "--", "sin saturar")):
        n = np.array([C.electrones(r, *m["banda_um"], op["d_mm"],
                                   d["pixel_um"], L["focal_mm"], t,
                                   d["qe"], 0.8, m["tau_atm"],
                                   m["zenit_sol"]) for r in rho])
        if ls == "-":
            a1.plot(rho, n / 1e3, color=c, ls=ls,
                    label=f"D = {op['d_mm']:.0f} mm")
        else:
            k = rho <= max(map(float, op["snr"]))
            a2.plot(rho[k], C.snr(n[k], d["lectura_e"]), color=c,
                    ls="-")
a1.axhline(d["pozo_e"] / 1e3, color="0.5", lw=0.7)
a1.text(0.03, d["pozo_e"] / 1e3 + 1.5, "pozo lleno", fontsize=7,
        color="0.3")
a1.set_xlabel("Reflectancia")
a1.set_ylabel("Electrones (miles)")
a1.set_title("Integración sin arrastre")
a1.legend(frameon=False, fontsize=6.8)
a2.set_xlabel("Reflectancia")
a2.set_ylabel("SNR")
a2.set_title("Ajustada para no saturar")
a2.text(0.25, 25, "las tres aperturas dan\nla misma curva", fontsize=7,
        color="0.3")
for a in (a1, a2):
    estilo.coma(a, "x")
fig.tight_layout(w_pad=1.0)
estilo.guardar(fig, "18-snr.png")
