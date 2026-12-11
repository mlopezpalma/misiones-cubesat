"""Figura 6.3: calendario de pasos del laboratorio (resultados/
06_pasos.json): cada barra es un paso con elevación ≥ 10° sobre el
Campus Nord de la UPC, con su duración real, en hora local; el gris
indica la elevación máxima. Órbita supuesta: SSO de 500 km con LTAN
10:30. Solo se dibujan las dos ventanas del día en que hay pasos."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

lab = json.loads((REPO / "resultados/06_pasos.json").read_text())
dias = lab["hipotesis"]["dias"]
VENTANAS = ((9.0, 13.0), (21.0, 25.0))   # la noche sigue tras las 24 h
fig, ejes = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.5), sharey=True)
for p in lab["pasos"]:
    t0 = p["aos_s"] / 3600
    dia, hora = int(t0 // 24), t0 % 24
    if hora < 3:          # pasos de madrugada: van con la noche anterior
        dia, hora = dia - 1, hora + 24
    e = p["el_max"]
    gris = "0.0" if e >= 60 else "0.35" if e >= 30 else "0.7"
    for ax, (a, b) in zip(ejes, VENTANAS):
        if a <= hora < b:
            ax.barh(dia + 1, p["duracion_s"] / 3600, left=hora,
                    height=0.6, color=gris, ec="0", lw=0.3)
for ax, (a, b), tit in zip(ejes, VENTANAS, ("Mañana", "Noche")):
    ax.set_xlim(a, b)
    ax.set_xticks(range(int(a), int(b) + 1))
    ax.set_xticklabels([f"{h % 24}" for h in range(int(a), int(b) + 1)])
    ax.set_xlabel("Hora local (CET)")
    ax.set_title(tit)
ejes[0].set_yticks(range(0, dias + 1))
ejes[0].set_ylim(dias + 0.6, -0.6)
ejes[0].set_ylabel("Día (0: noche anterior)")
fig.legend(handles=[Patch(color="0.0", label="ε máx. ≥ 60°"),
                    Patch(color="0.35", label="30–60°"),
                    Patch(color="0.7", label="10–30°")],
           frameon=False, loc="lower center", ncol=3,
           bbox_to_anchor=(0.5, -0.04))
fig.tight_layout(rect=(0, 0.07, 1, 1), w_pad=1.5)
estilo.guardar(fig, "06-lab-pasos.png")
