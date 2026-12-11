"""Ejercicio 2.10: comprobar el requisito S-3 (200 MB de carga útil
al día) con el presupuesto de datos del laboratorio 2, y buscar cuántos
pasos útiles al día hacen falta. Escribe resultados/02_e10_datos.json.
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "lab02", REPO / "laboratorios/02_requisitos.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

REQ_MB = 200.0          # requisito S-3: carga útil al día


def main():
    p = json.loads((REPO / "datos/02_presupuestos_ejemplo.json")
                   .read_text())
    d = L.datos(p)
    por_paso = d["capacidad_mb"] / p["datos"]["pasos_dia"]
    falta = REQ_MB + p["datos"]["telemetria_mb_dia"]
    sal = {"capacidad_mb": d["capacidad_mb"], "por_paso_mb": por_paso,
           "cumple": d["capacidad_mb"] >= falta,
           "pasos_necesarios": math.ceil(falta / por_paso)}
    (REPO / "resultados/02_e10_datos.json").write_text(
        json.dumps(sal, indent=1))
    print(sal)


if __name__ == "__main__":
    main()
