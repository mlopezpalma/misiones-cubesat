"""Genera datos/sintetico_tm_afsk1200.wav: una grabación SINTÉTICA de
la baliza de un CubeSat inventado, para el laboratorio del capítulo 17.

No es la señal de ningún satélite real. Ocho tramas AX.25 UI (origen
LIBRO-1, destino CQ) con un paquete CCSDS de telemetría cada una, en
AFSK a 1200 bit/s, audio a 19 200 muestras/s y 16 bits, con ruido
gaussiano a Eb/N₀ = 14 dB y una ráfaga de ruido que estropea la
sexta trama. Semilla 2026. Los valores de telemetría son inventados.
"""
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import protocolos as P  # noqa: E402

SALIDA = Path(__file__).with_name("sintetico_tm_afsk1200.wav")
FS = 19200
EBN0_DB = 14.0
N_TRAMAS = 8


def telemetria(k, rng):
    """Valores inventados que evolucionan como en un paso real: la
    batería se descarga en sombra y el panel se enfría."""
    return {"arranques_s": 3600 + 10 * k,
            "v_bat_mv": int(7900 - 6 * k + rng.integers(-3, 4)),
            "i_bat_ma": int(-310 + rng.integers(-15, 16)),
            "t_bat_dc": int(121 - k),
            "t_obc_dc": int(245 + rng.integers(-2, 3)),
            "t_panel_dc": int(-180 - 12 * k),
            "modo": 2, "reinicios": 3}


def ruido_sigma(ebn0_db, fs=FS):
    """σ del ruido real para una Eb/N₀ dada con una señal de amplitud 1
    (potencia 1/2): Eb = Tb/2 y N₀ = 2σ²/fs."""
    return float(np.sqrt(fs / (4 * P.BAUDIOS * 10 ** (ebn0_db / 10))))


def generar(semilla=2026):
    rng = np.random.default_rng(semilla)
    tramas = []
    for k in range(N_TRAMAS):
        pq = P.paquete_ccsds(0x1A, k, P.tm_a_bytes(telemetria(k, rng)))
        tramas.append(P.trama_ui(("CQ", 0), ("LIBRO", 1), pq))
    x = P.afsk(P.nrzi(P.hdlc(tramas)), FS)
    x = np.concatenate([np.zeros(int(0.3 * FS)), x,
                        np.zeros(int(0.3 * FS))])
    x = x + rng.normal(size=len(x)) * ruido_sigma(EBN0_DB)
    # ráfaga de interferencia sobre la sexta trama (inventada)
    centro = int(len(x) * 0.70)
    x[centro:centro + 400] += rng.normal(size=400) * 3.0
    pcm = np.clip(x / np.max(np.abs(x)) * 30000, -32767, 32767)
    with wave.open(str(SALIDA), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes(pcm.astype("<i2").tobytes())
    return SALIDA


if __name__ == "__main__":
    print(generar().name)
