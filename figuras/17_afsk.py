"""Figura 17.1: de los bits al audio y vuelta. Arriba, los bits de una
trama con relleno y NRZI; en medio, el audio AFSK con ruido; abajo,
la salida del discriminador y los instantes de muestreo."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import protocolos as P  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

FS = 19200
rng = np.random.default_rng(2026)
t = P.trama_ui(("CQ", 0), ("LIBRO", 1), b"TM")
bits = P.hdlc([t], preambulo=2)
niv = P.nrzi(bits)
x = P.afsk(niv, FS)
x = x + rng.normal(size=len(x)) * 0.35
d = P.discriminador(x, FS)
spb = FS // 1200
a, b = 14 * spb, 34 * spb          # 20 bits
tt = np.arange(a, b) / FS * 1e3
fig, ax = plt.subplots(3, 1, figsize=(estilo.ANCHO_IN, 3.2),
                       sharex=True)
k = np.arange(14, 34)
ax[0].step((k * spb) / FS * 1e3, [bits[i] for i in k], where="post",
           color="0.0", label="bit")
ax[0].step((k * spb) / FS * 1e3, [niv[i] + 1.5 for i in k],
           where="post", color="0.5", label="nivel NRZI")
ax[0].set_yticks([0, 1, 1.5, 2.5], ["0", "1", "esp.", "marca"])
ax[0].set_title("Bits (negro) y tono transmitido con NRZI (gris)")
ax[1].plot(tt, x[a:b], color="0.2", lw=0.5)
ax[1].set_ylabel("Audio")
ax[1].set_title("Audio AFSK con ruido: 1200 Hz (marca), 2200 Hz "
                "(espacio)")
ax[2].plot(tt, d[a:b] / np.max(np.abs(d[a:b])), color="0.0", lw=0.8)
ax[2].axhline(0, color="0.6", lw=0.5)
centros = (k * spb + spb // 2) / FS * 1e3
ax[2].plot(centros, np.sign(d[k * spb + spb // 2]) * 0.8, "o",
           color="0.4", ms=2.5)
ax[2].set_ylabel("Discrim.")
ax[2].set_xlabel("Tiempo (ms)")
ax[2].set_title("Energía en marca menos energía en espacio, y muestras")
for a_ in ax:
    a_.spines["left"].set_visible(True)
fig.tight_layout(h_pad=0.6)
estilo.guardar(fig, "17-afsk.png")
