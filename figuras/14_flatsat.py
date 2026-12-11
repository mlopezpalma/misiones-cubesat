"""Figura 14: laboratorio del FlatSat. Izquierda, desviación de Allan
del giróscopo con la recta de la hoja de datos (N/√τ). Derecha,
medidas del magnetómetro en el plano x-y antes y después de quitar
el desplazamiento estimado por el ajuste a una esfera."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "lab14", REPO / "laboratorios/14_flatsat.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
L = json.loads((REPO / "resultados/14_flatsat.json").read_text())
d = lab.cargar(REPO / "datos" / L["fuente"])
q = d["t_s"] < 300.0
fs = L["fs_hz"]
taus = np.array([0.2, 0.5, 1, 2, 5, 10, 20, 50])
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.4))
for j, (n, ls) in enumerate(zip("xyz", ["-", "--", ":"])):
    ad = [lab.allan(d["g" + n][q], fs, t) for t in taus]
    a1.loglog(taus, ad, ls, color="0", label="g" + n)
a1.loglog(taus, L["nsd_hoja"] / np.sqrt(taus), color="0.6", lw=2,
          alpha=0.6, label="N/√τ (hoja)")
a1.set_xlabel("τ (s)")
a1.set_ylabel("Desviación de Allan (°/s)")
a1.legend(frameon=False, fontsize=7)
m = np.column_stack([d["mx"], d["my"], d["mz"]])[~q]
c = np.array(L["offset_uT"])
a2.plot(m[:, 0], m[:, 1], ".", ms=1, color="0.6", label="Crudo")
a2.plot(m[:, 0] - c[0], m[:, 1] - c[1], ".", ms=1, color="0",
        label="Corregido")
a2.set_aspect("equal")
a2.set_xlabel("mx (μT)")
a2.set_ylabel("my (μT)")
a2.legend(frameon=False, fontsize=7, markerscale=5, loc="upper right")
for a in (a1, a2):
    estilo.coma(a, "x")
estilo.coma(a2, "y")
fig.tight_layout(w_pad=1.0)
estilo.guardar(fig, "14-flatsat.png")
