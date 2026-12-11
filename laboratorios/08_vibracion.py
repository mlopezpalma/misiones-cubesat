"""Laboratorio 8: vibración aleatoria de un CubeSat.

Uso: python laboratorios/08_vibracion.py [fn_Hz] [Q] [masa_kg]
Por defecto, un modo de 250 Hz con Q = 10 de un equipo de 0,2 kg (una
batería atornillada a una placa): HIPÓTESIS del libro, no medidas.
1) grms de los perfiles de GEVS; 2) respuesta de un oscilador de
1 GDL con Miles y con la integral exacta; 3) simulación temporal con
una señal gaussiana sintética (semilla 2026) durante la duración de
calificación (2 min); 4) carga equivalente de 3σ y margen.
Escribe resultados/08_vibracion.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import lanzamiento as L  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
FS_HZ = 10240.0          # muestreo: 5 veces la frecuencia máxima
DURACION_S = 120.0       # calificación: 2 min por eje (GEVS)


def perfiles():
    return {n: L.grms(p) for n, p in (("calificacion", L.GEVS_CALIF),
                                      ("aceptacion", L.GEVS_ACEPT),
                                      ("mano_obra", L.GEVS_MANO_OBRA))}


def barrido(q):
    """Miles frente a la integral exacta para fn de 30 a 1800 Hz."""
    fns = np.geomspace(30, 1800, 40)
    return [{"fn": float(f),
             "miles": L.miles(f, q, float(L.asd(L.GEVS_CALIF, f))),
             "exacta": L.respuesta_rms(L.GEVS_CALIF, f, q)}
            for f in fns]


def simular(fn, q):
    t, a = L.senal_aleatoria(L.GEVS_CALIF, DURACION_S, FS_HZ)
    y = L.respuesta_temporal(t, a, fn, q)
    y = y[int(0.5 * FS_HZ):]          # fuera el transitorio inicial
    s = float(y.std())
    return {"base_rms": float(a.std()), "resp_rms": s,
            "pico": float(np.abs(y).max()),
            "pico_sigma": float(np.abs(y).max() / s),
            "frac_3sigma": float(np.mean(np.abs(y) > 3 * s))}


def main(argv):
    fn = float(argv[0]) if argv else 250.0
    q = float(argv[1]) if len(argv) > 1 else 10.0
    m = float(argv[2]) if len(argv) > 2 else 0.2
    asd_fn = float(L.asd(L.GEVS_CALIF, fn))
    res = {"fn": fn, "q": q, "masa_kg": m, "asd_fn": asd_fn,
           "grms_perfiles": perfiles(),
           "miles": L.miles(fn, q, asd_fn),
           "exacta": L.respuesta_rms(L.GEVS_CALIF, fn, q),
           "barrido": barrido(q), "simulacion": simular(fn, q)}
    res["carga_3sigma_N"] = 3 * res["exacta"] * m * L.G0
    salida = REPO / "resultados/08_vibracion.json"
    salida.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    s = res["simulacion"]
    print(f"Miles {res['miles']:.2f} g; exacta {res['exacta']:.2f} g; "
          f"simulada {s['resp_rms']:.2f} g; "
          f"pico {s['pico_sigma']:.2f}σ")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
