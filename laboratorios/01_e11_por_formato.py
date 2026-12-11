"""Ejercicio 1.11: la tasa de éxito por formato, con su intervalo.

Reutiliza cargar() y tasa() del laboratorio; escribe
resultados/01_e11_por_formato.json.
"""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "lab", REPO / "laboratorios/01_base_datos.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)


def por_formato(filas):
    fmts = sorted({r["formato"] for r in filas},
                  key=lambda f: float(f.rstrip("U")))
    return {f: lab.tasa([r for r in filas if r["formato"] == f])
            for f in fmts}


def main(argv):
    ejemplo = REPO / "datos/ejemplo_misiones.csv"
    ruta = Path(argv[0]) if argv else ejemplo
    res = por_formato(lab.cargar(ruta))
    salida = REPO / "resultados/01_e11_por_formato.json"
    salida.write_text(json.dumps(res, indent=1))
    for f, t in res.items():
        lo, hi = t["ic95"]
        print(f"{f:5s} n={t['n']:4d} p={t['p']:.3f} "
              f"[{lo:.3f}, {hi:.3f}]")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
