"""Ejercicio 7.11: espesor de aluminio y masa de la caja de un 3U
frente a la tolerancia a la dosis del componente más sensible.

Reutiliza cargar() y analizar() del laboratorio; escribe
resultados/07_e11_tolerancias.json.
"""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "lab", REPO / "laboratorios/07_dosis.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)


def main(argv):
    ruta = Path(argv[0]) if argv else (
        REPO / "datos/dosis_espesor_sintetica.csv")
    t, d = lab.cargar(ruta)
    filas = []
    for tol in (0.5, 1.0, 2.0, 5.0, 10.0, 20.0):
        r = lab.analizar(t, d, 2.0, tol)
        filas.append({"tol_krad": tol, "t_mm": r["espesor_min_mm"],
                      "masa_kg": r.get("masa_caja_3U_kg")})
    (REPO / "resultados/07_e11_tolerancias.json").write_text(
        json.dumps(filas, indent=1))
    for f in filas:
        print(f"{f['tol_krad']:5.1f} krad: {f['t_mm']} mm, "
              f"{f['masa_kg']} kg")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
