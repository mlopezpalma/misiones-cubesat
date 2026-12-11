"""Figura 8.2: resultado del laboratorio. Izquierda: respuesta eficaz
de un oscilador de 1 GDL (Q = 10) al perfil de calificación de GEVS
según la ecuación de Miles y la integral exacta, frente a su
frecuencia propia. Derecha: histograma de la aceleración simulada
del modo de 250 Hz frente a la gaussiana, con las líneas de ±3σ."""
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import lanzamiento as L  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

res = json.loads((REPO / "resultados/08_vibracion.json").read_text())
b = res["barrido"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.5))
a1.semilogx([x["fn"] for x in b], [x["exacta"] for x in b], color="0",
            label="integral exacta")
a1.semilogx([x["fn"] for x in b], [x["miles"] for x in b], color="0.5",
            ls="--", label="Miles")
a1.set_xlabel("Frecuencia propia (Hz)")
a1.set_ylabel("Respuesta eficaz (g)")
a1.legend(frameon=False, fontsize=7)
estilo.coma(a1, "y")

t, a = L.senal_aleatoria(L.GEVS_CALIF, 120.0, 10240.0)
y = L.respuesta_temporal(t, a, res["fn"], res["q"])[5120:]
s = y.std()
a2.hist(y / s, bins=120, density=True, color="0.75", ec="0.75")
x = np.linspace(-5, 5, 400)
a2.plot(x, np.exp(-x * x / 2) / math.sqrt(2 * math.pi), color="0")
for k in (-3, 3):
    a2.axvline(k, color="0.3", lw=0.6, ls=":")
a2.set_yscale("log")
a2.set_ylim(1e-6, 1)
a2.set_xlabel("Aceleración / σ")
a2.set_ylabel("Densidad")
a2.set_xticks([-4, -3, -2, 0, 2, 3, 4])
estilo.coma(a2, "x")
a2.set_title(f"Modo de {res['fn']:.0f} Hz, 2 min", fontsize=7.5)
fig.tight_layout(w_pad=1.2)
estilo.guardar(fig, "08-lab.png")
