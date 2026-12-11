"""Laboratorio 7: dosis total de radiación de tu misión y blindaje.

Uso: python laboratorios/07_dosis.py [curva.csv] [años] [tol_krad]
Sin curva usa datos/dosis_espesor_sintetica.csv (SINTÉTICA). Con la
curva de SPENVIS de tu órbita (columnas espesor_mm y dosis_rad_anio,
dosis en silicio por año detrás de una esfera de aluminio), da la
dosis de la misión frente al espesor, el espesor mínimo con un margen
RDM = 2 (hipótesis) para un componente de tolerancia dada y la masa
de una caja de aluminio de ese espesor alrededor de un 3U.
Escribe resultados/07_dosis.json.
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import entorno as E  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
RDM = 2.0              # margen de diseño de radiación (hipótesis)


def cargar(ruta):
    with open(ruta, encoding="utf-8") as f:
        filas = [ln for ln in f if not ln.startswith("#")]
    r = list(csv.DictReader(filas))
    return ([float(x["espesor_mm"]) for x in r],
            [float(x["dosis_rad_anio"]) for x in r])


def analizar(t_mm, d_rad, anios, tol_krad):
    tol = tol_krad * 1e3
    t_min = E.espesor_minimo(t_mm, d_rad, anios, tol, RDM)
    tabla = {f"{t:g}": anios * float(E.dosis_interp(t_mm, d_rad, t))
             for t in (0.5, 1.0, 2.0, 3.0, 5.0)}
    res = {"anios": anios, "tolerancia_krad": tol_krad, "rdm": RDM,
           "dosis_mision_rad": tabla, "espesor_min_mm": t_min}
    if t_min is not None:
        res["masa_caja_3U_kg"] = E.masa_caja_al(100, 100, 340.5, t_min)
        res["masa_caja_3U_1mm_kg"] = E.masa_caja_al(100, 100, 340.5,
                                                    1.0)
    return res


def main(argv):
    ruta = Path(argv[0]) if argv else (
        REPO / "datos/dosis_espesor_sintetica.csv")
    anios = float(argv[1]) if len(argv) > 1 else 2.0
    tol = float(argv[2]) if len(argv) > 2 else 5.0
    t, d = cargar(ruta)
    res = analizar(t, d, anios, tol)
    res["fuente"] = ruta.name
    res["sintetico"] = "sintetica" in ruta.name
    salida = REPO / "resultados/07_dosis.json"
    salida.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    for k, v in res["dosis_mision_rad"].items():
        print(f"{k:>4} mm Al: {v / 1e3:7.2f} krad en {anios:g} años")
    print(f"espesor mínimo con RDM = {RDM:g}: {res['espesor_min_mm']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
