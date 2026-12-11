"""Genera los ejercicios paramétricos de un capítulo para un estudiante.

Uso: python ejercicios/generar.py 01 <identificador> [--soluciones]
Imprime Markdown. Sin --soluciones, solo los enunciados.
"""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ejercicios.comun import rng_de  # noqa: E402


def generar(cap: str, ident: str, soluciones: bool = False) -> str:
    mod = importlib.import_module(f"ejercicios.cap{cap}")
    out = [f"# Capítulo {int(cap)}: ejercicios paramétricos", ""]
    for i, f in enumerate(mod.EJERCICIOS, 1):
        enun, sol = f(rng_de(ident, cap, f.__name__))
        out += [f"**P{i}.** {enun}", ""]
        if soluciones:
            out += [f"*Solución.* {sol}", ""]
    return "\n".join(out)


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    print(generar(argv[0], argv[1], "--soluciones" in argv))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
