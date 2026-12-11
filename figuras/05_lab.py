"""Figura 5.3: resultado del laboratorio. Vida orbital frente a la
altitud de un 3U de 4 kg que gira al azar, con actividad solar baja y
alta constantes y la banda del ciclo solar (mínimo, mediana y máximo
según la fase de partida). Líneas de 5 y 25 años."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

res = json.loads((REPO / "resultados/05_vida_orbital.json").read_text())
cur = res["curva"]
h = [f["h_km"] for f in cur]


def col(k):
    return [min(f[k], 300.0) for f in cur]


fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.7))
ax.fill_between(h, col("ciclo_min"), col("ciclo_max"), color="0.85",
                label="ciclo solar: según la fase de partida")
ax.semilogy(h, col("ciclo_mediana"), color="0.3", ls="--",
            label="ciclo solar: mediana")
ax.semilogy(h, col("bajo"), color="0", label="actividad baja constante")
ax.semilogy(h, col("alto"), color="0.55", ls=":",
            label="actividad alta constante")
for p, t in ((5, "5 años (FCC, ESA)"), (25, "25 años (IADC, ISO)")):
    ax.axhline(p, color="0.5", lw=0.6)
    ax.text(305, p * 1.12, t, fontsize=7, color="0.3")
ax.set_xlabel("Altitud inicial de la órbita circular (km)")
ax.set_ylabel("Vida orbital (años)")
ax.set_ylim(0.02, 300)
ax.set_xlim(300, 700)
estilo.coma(ax, "y")
ax.legend(frameon=False, fontsize=7, loc="lower right")
s = res["satelite"]
ax.set_title(f"{s['formato']} de {s['masa_kg']:.1f} kg, "
             f"B = {s['B']:.1f} kg/m²".replace(".", ","))
fig.tight_layout()
estilo.guardar(fig, "05-lab.png")
