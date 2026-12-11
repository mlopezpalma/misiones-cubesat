"""Ejercicio 5.11: vida orbital según la fase del ciclo solar en que
termina la misión (el método de la ESA: mediana sobre un ciclo).

Reutiliza satelite() y vida_ciclo() del laboratorio.
Uso: python laboratorios/05_e11_fases.py [h_km] [formato] [masa_kg]
Escribe resultados/05_e11_fases.json.
"""
import importlib.util
import json
import statistics
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "lab", REPO / "laboratorios/05_vida_orbital.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)


def main(argv):
    h = float(argv[0]) if argv else 550.0
    nombre = argv[1] if len(argv) > 1 else "3U"
    masa = float(argv[2]) if len(argv) > 2 else 4.0
    sat = lab.satelite(nombre, masa)
    vidas = [lab.vida_ciclo(h, sat["B"], f) for f in lab.FASES]
    res = {"h_km": h, "satelite": sat, "fases": lab.FASES,
           "vidas_anios": vidas, "mediana": statistics.median(vidas),
           "fraccion_mas_5": sum(v > 5 for v in vidas) / len(vidas)}
    (REPO / "resultados/05_e11_fases.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    for f, v in zip(lab.FASES, vidas):
        print(f"{f:2d} años tras el mínimo: {v:5.2f} años")
    print(f"mediana {res['mediana']:.2f} años")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
