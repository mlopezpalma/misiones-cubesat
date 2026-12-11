"""Figura 17.2: BER de BPSK sin código (teoría y simulación) y con el
código convolucional de la CCSDS decodificado con Viterbi de decisión
dura (simulación, resultados/17_codigo.json)."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import enlace as E  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

R = json.loads((REPO / "resultados/17_codigo.json").read_text())
p = R["puntos"]
x = np.linspace(0, 10, 101)
fig, a = plt.subplots(figsize=(estilo.ANCHO_IN * 0.66, 2.5))
a.semilogy(x, [E.ber_bpsk(v) for v in x], color="0.0",
           label="BPSK sin código (teoría)")
a.semilogy([q["ebn0_db"] for q in p], [q["sin_codigo"] for q in p],
           "s", color="0.0", ms=3, mfc="white",
           label="sin código (simulación)")
cc = [(q["ebn0_db"], q["con_codigo"]) for q in p if q["con_codigo"] > 0]
a.semilogy(*zip(*cc), "o-", color="0.45", ms=3,
           label="K = 7, r = 1/2, Viterbi duro")
lim = 1 / R["n_bits"]
for q in p:
    if q["con_codigo"] == 0:
        a.annotate("", (q["ebn0_db"], lim), (q["ebn0_db"], lim * 8),
                   arrowprops=dict(arrowstyle="->", color="0.45"))
a.axhline(1e-3, color="0.8", lw=0.5)
a.set_ylim(5e-6, 0.5)
a.set_xlim(0, 10)
a.set_xlabel("Eb/N₀ por bit de información (dB)")
a.set_ylabel("BER")
a.legend(frameon=False, fontsize=6.5, loc="upper right")
estilo.coma(a, "x")
fig.tight_layout()
estilo.guardar(fig, "17-codigo.png")
