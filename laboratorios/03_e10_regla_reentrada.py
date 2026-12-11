"""Ejercicio 3.10: la regla de reentrada depende del caso: 5 años si
el integrador está sujeto a la FCC o la misión es de la ESA, 25 años
(IADC) en el resto. Casos INVENTADOS del laboratorio 3; los
integradores de cada caso también son inventados.
Escribe resultados/03_e10_regla_reentrada.json."""
import importlib.util
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "lab03", REPO / "laboratorios/03_decision_regulatoria.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

CON_FCC_O_ESA = {"C1", "C2", "C3", "C5", "C6"}     # supuesto


def reentrada(c):
    plazo = 5 if c.get("fcc_o_esa") else 25
    return plazo, c["vida_tras_fin_anios"] <= plazo


def main():
    casos = json.loads((REPO / "datos/03_casos_ejemplo.json")
                       .read_text())["casos"]
    sal = {}
    for c in casos:
        c["fcc_o_esa"] = c["id"] in CON_FCC_O_ESA
        plazo, ok = reentrada(c)
        sal[c["id"]] = {"plazo": plazo, "cumple": ok}
    sal["cumplen"] = sum(v["cumple"] for v in sal.values())
    (REPO / "resultados/03_e10_regla_reentrada.json").write_text(
        json.dumps(sal, indent=1))
    print(sal)


if __name__ == "__main__":
    main()
