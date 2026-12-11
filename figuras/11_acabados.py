"""Figura 11.1: temperatura media del 3U del laboratorio, como un solo
nodo que gira al azar, con cada acabado de Henninger (1984), en el
caso caliente y en el frío, frente a su cociente α/ε."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/11_modelo_termico.json").read_text())
A = L["acabados"]
cortos = {"Pintura blanca Z-93": "Z-93", "Anodizado claro": "anod. claro",
          "Anodizado negro": "anod. negro", "Aluminio sin tratar": "Al",
          "Aluminio pulido": "Al pulido", "Oro electrodepositado": "oro"}
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.5))
for nom, v in A.items():
    x = v["alfa"] / v["eps"]
    ax.plot([x, x], [v["frio"], v["caliente"]], color="0", lw=1.2)
    ax.plot(x, v["caliente"], "^", color="0", ms=4)
    ax.plot(x, v["frio"], "v", color="0.5", ms=4)
    izq = cortos[nom] == "Al"
    ax.text(x / 1.1 if izq else x * 1.1, v["caliente"], cortos[nom],
            fontsize=7, va="center", ha="right" if izq else "left")
ax.set_xscale("log")
ax.axhspan(0, 45, color="0.9", zorder=0)
ax.text(0.16, 47, "carga de la batería (0–45 °C)", fontsize=7)
ax.set_xlabel("α/ε del acabado")
ax.set_ylabel("Temperatura media (°C)")
ax.set_xticks([0.2, 0.5, 1, 2, 5, 10], ["0,2", "0,5", "1", "2", "5",
                                        "10"])
ax.minorticks_off()
ax.set_xlim(0.14, 16)
fig.tight_layout()
estilo.guardar(fig, "11-acabados.png")
