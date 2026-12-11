"""Figura 7.2: resultado del laboratorio con la curva dosis-espesor
SINTÉTICA del repositorio: dosis de la misión (2 años) frente al
espesor de aluminio, multiplicada por el margen RDM = 2, y la
tolerancia del componente (5 krad, hipótesis)."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import entorno as E  # noqa: E402

estilo.aplicar()
import importlib.util  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "lab", REPO / "laboratorios/07_dosis.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
res = json.loads((REPO / "resultados/07_dosis.json").read_text())
t, d = lab.cargar(REPO / "datos/dosis_espesor_sintetica.csv")
tt = np.linspace(min(t), max(t), 400)
an, rdm, tol = res["anios"], res["rdm"], res["tolerancia_krad"]
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.6))
ax.semilogy(t, np.array(d) * an / 1e3, "o", color="0", ms=3,
            label=f"curva sintética × {an:g} años")
ax.semilogy(tt, E.dosis_interp(t, d, tt) * an / 1e3, color="0", lw=0.8)
ax.semilogy(tt, rdm * E.dosis_interp(t, d, tt) * an / 1e3, color="0.5",
            ls="--", label=f"× RDM = {rdm:g}")
ax.axhline(tol, color="0.3", lw=0.6, ls=":")
ax.text(7.2, tol * 1.15, f"tolerancia: {tol:g} krad", fontsize=7)
ax.axvline(res["espesor_min_mm"], color="0.6", lw=0.6)
ax.set_xlabel("Espesor de aluminio (mm)")
ax.set_ylabel("Dosis en la misión (krad(Si))")
ax.legend(frameon=False, fontsize=7)
estilo.coma(ax, "y")
fig.tight_layout()
estilo.guardar(fig, "07-lab-dosis.png")
