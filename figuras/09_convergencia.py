"""Figura 9.1: convergencia de los modelos numéricos del panel del
laboratorio. Error relativo de la primera frecuencia frente a la
solución exacta: FEM de vigas (panel desplegado, modos 1 y 2) y
diferencias finitas (panel plegado, apoyado en sus bordes)."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/09_panel.json").read_text())
d, p = L["desplegado"], L["plegado"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.3))
n = [int(k) for k in d["fem_hz"]]
for modo, est, et in ((0, "o-", "modo 1"), (1, "s--", "modo 2")):
    e = [abs(d["fem_hz"][str(k)][modo] / d["f_analitica_hz"][modo] - 1)
         for k in n]
    a1.loglog(n, [max(x, 1e-9) * 100 for x in e], est, color="0",
              ms=3.5, label=et)
a1.set_xlabel("Elementos de viga")
a1.set_ylabel("Error de la frecuencia (%)")
a1.set_title("Desplegado: FEM")
a1.legend(frameon=False)
nx = [int(k) for k in p["fd_hz"]]
e = [abs(p["fd_hz"][str(k)] / p["f_placa_hz"] - 1) * 100 for k in nx]
a2.loglog(nx, e, "o-", color="0", ms=3.5, label="calculado")
a2.loglog(nx, [e[0] * (nx[0] / k) ** 2 for k in nx], ":", color="0.4",
          label="pendiente −2")
a2.set_xlabel("Puntos interiores a lo ancho")
a2.set_title("Plegado: diferencias finitas")
a2.legend(frameon=False)
a1.set_xticks(n, [str(k) for k in n])
a2.set_xticks(nx, [str(k) for k in nx])
a2.minorticks_off()
a1.minorticks_off()
for a in (a1, a2):
    a.yaxis.set_major_formatter(plt.FuncFormatter(
        lambda v, _: f"{v:g}".replace(".", ",")))
fig.tight_layout(w_pad=1.5)
estilo.guardar(fig, "09-convergencia.png")
