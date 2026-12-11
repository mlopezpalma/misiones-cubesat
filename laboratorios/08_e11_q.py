"""Ejercicio 8.11: influencia del factor de calidad Q en la respuesta
de un modo de 250 Hz al perfil de calificación de GEVS.

Reutiliza las funciones del laboratorio; escribe
resultados/08_e11_q.json.
"""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "lab", REPO / "laboratorios/08_vibracion.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
L = lab.L


def main(argv):
    fn = float(argv[0]) if argv else 250.0
    filas = []
    for q in (5, 10, 25, 50):
        asd_fn = float(L.asd(L.GEVS_CALIF, fn))
        filas.append({"q": q, "miles": L.miles(fn, q, asd_fn),
                      "exacta": L.respuesta_rms(L.GEVS_CALIF, fn, q),
                      "pico3s": 3 * L.miles(fn, q, asd_fn)})
    (REPO / "resultados/08_e11_q.json").write_text(
        json.dumps({"fn": fn, "filas": filas}, indent=1))
    for f in filas:
        print(f"Q = {f['q']:3d}: Miles {f['miles']:6.2f} g, "
              f"exacta {f['exacta']:6.2f} g")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
