"""Laboratorio 3: casos de decisión regulatoria.

Para cada caso de un JSON, aplica unas reglas SIMPLIFICADAS (para
discutir, no para decidir) y explica cada conclusión:
- servicio de aficionados por satélite: sin interés pecuniario
  (RR n.º 1.56 y 1.57) y sin cifrado que oculte el significado, salvo
  los telecomandos (RR n.º 25.2A, según copias secundarias);
- Resolución 32 (CMR-19): ≤ 3 años de operación, ≤ 10 satélites,
  masa típica ≤ 100 kg por satélite;
- reentrada: ≤ 25 años tras el fin de misión (IADC-02-01 Rev. 4) y
  ≤ 5 años (FCC 47 CFR § 25.283, ESA ESSB-ST-U-007);
- control de exportación: revisar la clasificación si el satélite
  sale de la UE para lanzarse (Reglamento (UE) 2021/821).
Sin argumentos usa los casos INVENTADOS de datos/03_casos_ejemplo.json.
Escribe resultados/03_decision_regulatoria.json.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RES32 = {"anios": 3, "satelites": 10, "masa_kg": 100}
PLAZO = {"IADC": 25, "FCC y ESA": 5}


def aficionado(c):
    """(veredicto, motivos): 'sí', 'no' o 'dudoso'."""
    no = []
    if c["lucro"] or c["datos_venta"]:
        no.append("hay interés pecuniario (lucro o venta de datos)")
    if c["cifrado"] not in ("ninguno", "telecomando"):
        no.append("cifra datos que no son telecomandos")
    if no:
        return "no", no
    if c.get("finalidad") == "investigacion":
        return "dudoso", ["investigación profesional: consultar a la "
                          "administración y a la IARU"]
    return "sí", ["sin interés pecuniario; cifrado, como mucho, en "
                  "los telecomandos"]


def resolucion32(c):
    fallos = []
    if c["anios_operacion"] > RES32["anios"]:
        fallos.append(f"más de {RES32['anios']} años de operación")
    if c["satelites"] > RES32["satelites"]:
        fallos.append(f"más de {RES32['satelites']} satélites")
    if c["masa_kg"] > RES32["masa_kg"]:
        fallos.append("más de 100 kg por satélite (nota 1)")
    return ("sí" if not fallos else "no"), fallos


def reentrada(c):
    return {k: c["vida_tras_fin_anios"] <= v for k, v in PLAZO.items()}


def decidir(c):
    af, mot_af = aficionado(c)
    r32, mot_r32 = resolucion32(c)
    return {"id": c["id"], "aficionado": af,
            "motivos_aficionado": mot_af,
            "res32": r32, "motivos_res32": mot_r32,
            "reentrada": reentrada(c),
            "exportacion": ("revisar clasificación"
                            if c["lanzamiento_fuera_ue"] else "—")}


def main(argv):
    ruta = (Path(argv[0]) if argv
            else REPO / "datos/03_casos_ejemplo.json")
    casos = json.loads(ruta.read_text())["casos"]
    res = [decidir(c) for c in casos]
    for r in res:
        print(f"{r['id']}: aficionado {r['aficionado']}, "
              f"Res. 32 {r['res32']}, reentrada {r['reentrada']}")
    cuenta = {k: sum(r["aficionado"] == k for r in res)
              for k in ("sí", "no", "dudoso")}
    sal = {"casos": res, "cuenta_aficionado": cuenta,
           "res32_si": sum(r["res32"] == "sí" for r in res),
           "cumplen_5": sum(r["reentrada"]["FCC y ESA"] for r in res),
           "cumplen_25": sum(r["reentrada"]["IADC"] for r in res)}
    out = REPO / "resultados" / "03_decision_regulatoria.json"
    out.write_text(json.dumps(sal, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
