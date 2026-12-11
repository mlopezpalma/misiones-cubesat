"""Laboratorio 1: éxitos y fallos de nanosatélites por año,
por tipo de organización y por subsistema.

Uso: python laboratorios/01_base_datos.py [misiones.csv]
Sin argumento usa datos/ejemplo_misiones.csv (SINTÉTICO).
Columnas: id, anio, formato, organizacion, estado, subsistema.
Escribe resultados/01_base_datos.json.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones.estadistica import wilson  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
FALLOS = {"doa", "fallo_temprano"}   # falló en órbita
LANZ = "fallo_lanzamiento"           # no llegó a órbita


def cargar(ruta):
    with open(ruta, newline="", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    for r in filas:
        r["anio"] = int(r["anio"])
    return filas


def tasa(filas):
    """Éxitos entre los que llegaron a órbita, con Wilson 95 %."""
    en_orbita = [r for r in filas if r["estado"] != LANZ]
    n = len(en_orbita)
    k = sum(r["estado"] not in FALLOS for r in en_orbita)
    lo, hi = wilson(k, n) if n else (float("nan"),) * 2
    return {"n": n, "exitos": k, "p": k / n if n else None,
            "ic95": [lo, hi]}


def analizar(filas):
    anios = sorted({r["anio"] for r in filas})
    por_anio = {a: tasa([r for r in filas if r["anio"] == a])
                for a in anios}
    orgs = sorted({r["organizacion"] for r in filas})
    por_org = {o: tasa([r for r in filas
                        if r["organizacion"] == o]) for o in orgs}
    pareto = Counter(r["subsistema"] or "desconocido"
                     for r in filas if r["estado"] in FALLOS)
    return {
        "n_total": len(filas),
        "n_lanzamiento_fallido": sum(r["estado"] == LANZ
                                     for r in filas),
        "global": tasa(filas),
        "lanzados_por_anio": {a: sum(r["anio"] == a for r in filas)
                              for a in anios},
        "por_anio": por_anio,
        "por_organizacion": por_org,
        "pareto_subsistemas": pareto.most_common(),
    }


def main(argv):
    ejemplo = REPO / "datos/ejemplo_misiones.csv"
    ruta = Path(argv[0]) if argv else ejemplo
    res = analizar(cargar(ruta))
    res["fuente"] = ruta.name
    res["sintetico"] = ruta.name == "ejemplo_misiones.csv"
    salida = REPO / "resultados/01_base_datos.json"
    salida.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    g = res["global"]
    print(f"{res['n_total']} misiones; en órbita {g['n']}; "
          f"éxito {g['p']:.3f} "
          f"[{g['ic95'][0]:.3f}, {g['ic95'][1]:.3f}]")
    for o, t in res["por_organizacion"].items():
        print(f"  {o:12s} n={t['n']:4d} p={t['p']:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
