"""Figura 1.2: por qué importa el tamaño. Izquierda, área media
(Cauchy, S/4) por unidad de masa, a masa máxima. Derecha, potencia
media en órbita por unidad de masa con células en todas las caras,
girando al azar, a 500 km y β = 0."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import cubesat as C  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

piezas = [C.POCKETQUBE_1P] + list(C.FORMATOS.values())
nombres = [f.nombre.replace(".", ",") for f in piezas]
am = [f.superficie_m2 / 4 / f.masa_max_kg * 1e4 for f in piezas]
fe = C.caida_eclipse(500.0)
wkg = []
for f in C.FORMATOS.values():
    _, p = C.potencia_volteo(f, C.potencia_celula())
    wkg.append(p * (1 - fe) / f.masa_max_kg)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.3))
a1.bar(nombres, am, color="0.55", ec="0", lw=0.5)
a1.set_ylabel("Área media / masa (cm²/kg)")
a1.set_title("Resistencia: A/m")
a2.bar(nombres[1:], wkg, color="0.8", ec="0", lw=0.5)
a2.set_ylabel("Potencia media / masa (W/kg)")
a2.set_title("Potencia sin paneles desplegables")
estilo.coma(a2, "y", 1)
for a in (a1, a2):
    a.tick_params(axis="x", rotation=0)
fig.tight_layout(w_pad=1.5)
estilo.guardar(fig, "01-escala.png")
