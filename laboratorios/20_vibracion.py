"""Laboratorio 20: campaña virtual de vibración aleatoria de un CubeSat.

Uso: python laboratorios/20_vibracion.py [--fn 180] [--q 20]
       [--rigidez 0.85] [--umbral 0.05]
Modelo SUPUESTO: la pila de tarjetas de un 3U como un oscilador de un
grado de libertad (fn = 180 Hz, Q = 20) sobre la mesa vibrante. Perfil
de ensayo: envolvente de GEVS (calificación, límite + 3 dB) y del
mínimo de mano de obra (GSFC-STD-7000B, tablas 2.4-3 y 2.4-4).
Dos escenarios: «sano» y «tornillo» (durante el ensayo a nivel se
afloja un tornillo y la rigidez baja al 85 %). Escribe
resultados/20_vibracion.json.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import ait as A  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
FS = 8192.0          # Hz, muestreo del controlador virtual
T_FIRMA = 30.0       # s, firma de bajo nivel
T_NIVEL = 60.0       # s, 1 min por eje (GEVS, protovuelo)
G_FIRMA = 0.5        # grms de la firma


def perfil_ensayo():
    """Envolvente de calificación y mano de obra: puntos (f, ASD)."""
    f, a = A.envolvente(A.GEVS_CALIF, A.GEVS_MANO_OBRA)
    return list(zip(f, a))


def firma(fn, zeta, rng):
    """Prueba de firma: ruido de bajo nivel y pico de |H|."""
    p = A.escalar_db(A.GEVS_CALIF,
                     20 * math.log10(G_FIRMA / A.grms(A.GEVS_CALIF)))
    _, x = A.senal_aleatoria(p, T_FIRMA, FS, rng)
    y = A.respuesta(x, FS, fn, zeta)
    return A.frecuencia_propia(x, y, FS)


def ensayo(fn, q, rigidez, umbral, rng):
    zeta = 1 / (2 * q)
    f_antes = firma(fn, zeta, rng)
    perfil = perfil_ensayo()
    _, x = A.senal_aleatoria(perfil, T_NIVEL, FS, rng)
    y = A.respuesta(x, FS, fn, zeta)
    fn_despues = fn * math.sqrt(rigidez)   # k → rigidez·k
    f_despues = firma(fn_despues, zeta, rng)
    cambio = f_despues / f_antes - 1
    return {
        "fn_hz": fn, "q": q,
        "firma_antes_hz": f_antes, "firma_despues_hz": f_despues,
        "cambio": cambio, "supera_umbral": abs(cambio) > umbral,
        "grms_entrada": float(x.std()),
        "grms_respuesta": float(y.std()),
        "miles_g": A.miles(fn, q, float(A.asd(A.GEVS_CALIF, fn))),
        "pico_respuesta_g": float(np.abs(y).max()),
        "desp_rms_mm": A.desplazamiento_rms(float(y.std()), fn) * 1e3,
    }


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--fn", type=float, default=180.0)
    ap.add_argument("--q", type=float, default=20.0)
    ap.add_argument("--rigidez", type=float, default=0.85)
    ap.add_argument("--umbral", type=float, default=0.05)
    a = ap.parse_args(argv)
    rng = np.random.default_rng(2026)
    res = {"perfil_grms": A.grms(A.GEVS_CALIF), "umbral": a.umbral,
           "sano": ensayo(a.fn, a.q, 1.0, a.umbral, rng),
           "tornillo": ensayo(a.fn, a.q, a.rigidez, a.umbral, rng),
           "rigidez_defecto": a.rigidez, "sintetico": True}
    (REPO / "resultados/20_vibracion.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    for k in ("sano", "tornillo"):
        e = res[k]
        print(f"{k:8s} entrada {e['grms_entrada']:.2f} grms; respuesta "
              f"{e['grms_respuesta']:.1f} grms (Miles "
              f"{e['miles_g']:.1f}); firma {e['firma_antes_hz']:.0f} → "
              f"{e['firma_despues_hz']:.0f} Hz "
              f"({100 * e['cambio']:+.1f} %)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
