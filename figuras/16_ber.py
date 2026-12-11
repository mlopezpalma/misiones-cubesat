"""Figura 16.3: probabilidad de error de bit frente a Eb/N₀ para BPSK
coherente y FSK binaria no coherente, con el límite de Shannon."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import enlace as E  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

x = np.linspace(-2, 16, 181)
fig, a = plt.subplots(figsize=(estilo.ANCHO_IN * 0.62, 2.4))
a.semilogy(x, [E.ber_bpsk(v) for v in x], color="0.0",
           label="BPSK coherente")
a.semilogy(x, [E.ber_fsk_nc(v) for v in x], color="0.45", ls="--",
           label="FSK no coherente")
a.axvline(E.limite_shannon(), color="0.6", ls=":")
a.text(E.limite_shannon() + 0.3, 2e-7, "límite de\nShannon",
       fontsize=7, color="0.3")
for m, ls in (("bpsk", "-"), ("fsk_nc", "--")):
    v = E.ebn0_requerida(1e-5, m)
    a.plot([v], [1e-5], "o", color="0.2", ms=3)
a.axhline(1e-5, color="0.75", lw=0.5)
a.set_ylim(1e-8, 0.5)
a.set_xlabel("Eb/N₀ (dB)")
a.set_ylabel("Probabilidad de error de bit")
a.legend(frameon=False, fontsize=6.8, loc="lower left")
estilo.coma(a, "x")
fig.tight_layout()
estilo.guardar(fig, "16-ber.png")
