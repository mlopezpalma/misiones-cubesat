"""Genera datos/ejemplo_misiones.csv: misiones SINTÉTICAS para probar
el laboratorio del capítulo 1 sin descargar nada.

No son misiones reales. Las proporciones son inventadas para que el
análisis tenga algo que encontrar; las cifras reales salen de una base
de datos pública (lee laboratorios/LEEME.md).
"""
import csv
import sys
from pathlib import Path

import numpy as np

SALIDA = Path(__file__).with_name("ejemplo_misiones.csv")
CAMPOS = ["id", "anio", "formato", "organizacion", "estado",
          "subsistema"]
FORMATOS = ["1U", "1.5U", "2U", "3U", "6U", "12U"]
ORGS = ["universidad", "empresa", "agencia"]
# probabilidad (inventada) de fallo temprano o DOA por organización
P_FALLO = {"universidad": 0.35, "empresa": 0.15, "agencia": 0.20}
SUBS = ["EPS", "COMMS", "OBC", "ADCS", "despliegue", "desconocido"]
P_SUBS = [0.25, 0.25, 0.10, 0.05, 0.10, 0.25]


def generar(n=600, semilla=2026):
    rng = np.random.default_rng(semilla)
    filas = []
    anios = np.arange(2005, 2026)
    peso = np.exp(0.18 * (anios - 2005))   # crecimiento inventado
    for i in range(n):
        anio = int(rng.choice(anios, p=peso / peso.sum()))
        org = str(rng.choice(ORGS, p=[0.45, 0.45, 0.10]))
        fmt = str(rng.choice(FORMATOS,
                             p=[0.25, 0.03, 0.07, 0.45, 0.15, 0.05]))
        u = rng.random()
        if u < 0.04:
            estado, sub = "fallo_lanzamiento", ""
        elif u < 0.04 + P_FALLO[org] * (1.3 - (anio - 2005) / 40):
            estado = str(rng.choice(["doa", "fallo_temprano"]))
            sub = str(rng.choice(SUBS, p=P_SUBS))
        else:
            estado, sub = "exito", ""
        filas.append({"id": f"SIN-{i:04d}", "anio": anio,
                      "formato": fmt, "organizacion": org,
                      "estado": estado, "subsistema": sub})
    return filas


def main():
    filas = generar()
    with SALIDA.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(filas)
    print(f"{len(filas)} misiones sintéticas en {SALIDA.name}")


if __name__ == "__main__":
    sys.exit(main())
