"""Laboratorio 17: decodificar la telemetría de una grabación de audio.

Uso: python laboratorios/17_decodificar.py [grabacion.wav]
Sin argumento usa datos/sintetico_tm_afsk1200.wav (SINTÉTICA: la
genera datos/generar_grabacion_afsk.py). Con una grabación real de
AFSK a 1200 bit/s (por ejemplo, el audio de una observación pública de
SatNOGS convertido a WAV mono), lista las tramas AX.25 válidas.
Después mide, con tramas simuladas, la tasa de tramas recibidas frente
a Eb/N₀ y la compara con la teoría de la FSK no coherente.
Escribe resultados/17_decodificar.json.
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import enlace as E  # noqa: E402
from misiones import protocolos as P  # noqa: E402

REPO = Path(__file__).resolve().parents[1]


def leer_wav(ruta):
    with wave.open(str(ruta), "rb") as w:
        fs, n, an = w.getframerate(), w.getnframes(), w.getsampwidth()
        canales = w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype="<i2" if an == 2
                          else np.uint8).astype(float)
    if canales > 1:
        x = x.reshape(-1, canales).mean(axis=1)
    if fs % 1200:
        raise SystemExit(f"{fs} Hz no es múltiplo de 1200: remuestrea")
    return x / (np.max(np.abs(x)) or 1), fs


def decodificar(x, fs):
    """Todas las tramas entre banderas y las que pasan la FCS."""
    bits = P.de_nrzi(P.muestrear(P.discriminador(x, fs), fs))
    crudas = P.buscar_tramas(bits)
    buenas = [t for t in (P.leer_trama(c) for c in crudas) if t]
    return crudas, buenas


def interpretar(trama):
    """La información de la trama: un paquete CCSDS de telemetría."""
    pq = P.leer_paquete(trama["info"])
    tm = P.tm_de_bytes(pq["datos"])
    return {"origen": "-".join(map(str, trama["origen"])),
            "apid": pq["apid"], "contador": pq["contador"], **tm}


def barrido(ebn0s, n_tramas=40, fs=19200, semilla=2026):
    """Proporción de tramas recibidas frente a Eb/N₀ (Monte Carlo) y la
    teoría (1 − BER)ⁿ con la BER de la FSK no coherente."""
    rng = np.random.default_rng(semilla)
    t = P.trama_ui(("CQ", 0), ("LIBRO", 1), bytes(range(20)))
    nbits = len(P.rellenar(P.a_bits(t)))
    limpio = P.afsk(P.nrzi(P.hdlc([t] * n_tramas)), fs)
    res = []
    for e in ebn0s:
        s = np.sqrt(fs / (4 * P.BAUDIOS * 10 ** (e / 10)))
        x = limpio + rng.normal(size=len(limpio)) * s
        ok = len(P.demodular(x, fs)) / n_tramas
        teo = (1 - E.ber_fsk_nc(e)) ** nbits
        res.append({"ebn0_db": e, "recibidas": ok, "teoria": teo})
    return res, nbits


def main(argv):
    ruta = Path(argv[0]) if argv else (REPO /
                                      "datos/sintetico_tm_afsk1200.wav")
    x, fs = leer_wav(ruta)
    crudas, buenas = decodificar(x, fs)
    tm = [interpretar(t) for t in buenas] if not argv else []
    res = {"fuente": ruta.name, "sintetico": not argv, "fs": fs,
           "duracion_s": len(x) / fs, "tramas_entre_banderas":
           len(crudas), "tramas_validas": len(buenas),
           "telemetria": tm}
    res["barrido"], res["bits_trama"] = barrido(
        [6.0, 8.0, 10.0, 11.0, 12.0, 13.0, 14.0, 16.0])
    (REPO / "resultados/17_decodificar.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    print(f"{ruta.name}: {len(crudas)} tramas, {len(buenas)} válidas")
    for f in tm:
        print(f"  #{f['contador']:2d}  {f['v_bat_mv']} mV  "
              f"{f['t_panel_dc'] / 10:+.1f} °C")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
