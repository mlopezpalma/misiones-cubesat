"""Corrige el diagnóstico de una parte y propone itinerario.

Uso: python ia/diagnostico/diagnostico.py parte1.json 1,1,2,1,2,1,1,1,1,2
(las respuestas son los índices de opción, desde 0, en orden).
"""
import json
import sys
from pathlib import Path


def corregir(banco, respuestas):
    preguntas = banco["preguntas"]
    if len(respuestas) != len(preguntas):
        raise ValueError(f"hacen falta {len(preguntas)} respuestas")
    fallos = [p["id"] for p, r in zip(preguntas, respuestas)
              if r != p["clave"]]
    nota = len(preguntas) - len(fallos)
    itinerario = next(k for k, (a, b) in banco["umbrales"].items()
                      if a <= nota <= b)
    temas = sorted({p["tema"] for p in preguntas if p["id"] in fallos})
    return {"aciertos": nota, "itinerario": itinerario,
            "fallos": fallos, "temas_a_reforzar": temas}


def main(argv):
    banco = json.loads((Path(__file__).parent / argv[0]).read_text())
    resp = [int(x) for x in argv[1].split(",")]
    print(json.dumps(corregir(banco, resp), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
