"""Ganancia del código convolucional de la CCSDS (K = 7, r = 1/2) con
decodificación de Viterbi de decisión dura, por Monte Carlo.

Uso: python laboratorios/17_codigo.py
BPSK con ruido gaussiano; la misma energía por bit de información con
código y sin él. Semilla 2026. Escribe resultados/17_codigo.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import enlace as E  # noqa: E402
from misiones import protocolos as P  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
EBN0 = [1.0, 2.0, 3.0, 4.0, 4.5, 5.0, 5.5, 6.0]
N_BITS = 60000


def main():
    rng = np.random.default_rng(2026)
    bits = rng.integers(0, 2, N_BITS).tolist()
    filas = []
    for e in EBN0:
        sin = P.ber_bpsk_simulada(bits, e, rng)
        con = P.ber_bpsk_simulada(bits, e, rng, codificado=True)
        filas.append({"ebn0_db": e, "sin_codigo": sin,
                      "con_codigo": con, "teoria_sin": E.ber_bpsk(e)})
        print(f"{e:4.1f} dB  sin {sin:.2e}  con {con:.2e}")
    res = {"n_bits": N_BITS, "puntos": filas}
    (REPO / "resultados/17_codigo.json").write_text(
        json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
