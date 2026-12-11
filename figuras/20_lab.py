"""Figura 20.2: el laboratorio de vibración. Izquierda, firma (|H|²)
antes y después del ensayo con el tornillo flojo. Derecha, ASD de la
entrada y de la respuesta de la tarjeta (modelo SUPUESTO)."""
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import ait as A  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

FS, FN, Q, K = 8192.0, 180.0, 20.0, 0.85
z = 1 / (2 * Q)
rng = np.random.default_rng(2026)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.4))
p_bajo = A.escalar_db(A.GEVS_CALIF,
                      20 * math.log10(0.5 / A.grms(A.GEVS_CALIF)))
for fn, est, nom in ((FN, "-", "antes"),
                     (FN * math.sqrt(K), "--", "después")):
    _, x = A.senal_aleatoria(p_bajo, 30.0, FS, rng)
    y = A.respuesta(x, FS, fn, z)
    f, pb = A.asd_estimado(x, FS, 8192)
    _, pr = A.asd_estimado(y, FS, 8192)
    m = (f > 100) & (f < 260)
    a1.semilogy(f[m], pr[m] / pb[m], est, color="0", lw=0.8, label=nom)
a1.set_xlabel("Frecuencia (Hz)")
a1.set_ylabel("|H|² medida")
a1.set_title("Firma de bajo nivel (0,5 grms)")
a1.legend(frameon=False)
_, x = A.senal_aleatoria(A.GEVS_CALIF, 60.0, FS, rng)
y = A.respuesta(x, FS, FN, z)
f, pb = A.asd_estimado(x, FS)
_, pr = A.asd_estimado(y, FS)
m = (f >= 20) & (f <= 2000)
a2.loglog(f[m], pb[m], color="0.6", lw=0.7, label="entrada")
a2.loglog(f[m], pr[m], color="0", lw=0.7, label="tarjeta")
a2.set_xlabel("Frecuencia (Hz)")
a2.set_ylabel("ASD (g²/Hz)")
a2.set_title("Ensayo a 14,1 grms")
a2.legend(frameon=False, loc="lower left")
estilo.coma(a2, "x")
fig.tight_layout(w_pad=1.2)
estilo.guardar(fig, "20-lab.png")
