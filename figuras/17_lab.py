"""Figura 17.3: proporción de tramas AX.25 recibidas por el
demodulador del laboratorio frente a Eb/N₀, y la teoría (1 − BER)ⁿ de
la FSK no coherente (resultados/17_decodificar.json)."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import enlace as E  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/17_decodificar.json").read_text())
b = L["barrido"]
e = [q["ebn0_db"] for q in b]
fig, a = plt.subplots(figsize=(estilo.ANCHO_IN * 0.62, 2.3))
import numpy as np  # noqa: E402
xx = np.linspace(min(e), max(e), 121)
a.plot(xx, [(1 - E.ber_fsk_nc(v)) ** L["bits_trama"] for v in xx],
       color="0.5", ls="--",
       label="teoría, FSK no coherente")
a.plot(e, [q["recibidas"] for q in b], "o-", color="0.0", ms=3,
       label="demodulador del laboratorio")
a.set_xlabel("Eb/N₀ (dB)")
a.set_ylabel("Tramas recibidas")
a.set_title(f"Trama de {L['bits_trama']} bits")
a.legend(frameon=False, fontsize=6.8, loc="upper left")
estilo.coma(a, "y")
fig.tight_layout()
estilo.guardar(fig, "17-lab.png")
