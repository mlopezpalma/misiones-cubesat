"""Laboratorio 22: cronograma con Monte Carlo, registro de riesgos y
valor ganado de un CubeSat universitario.

Uso: python laboratorios/22_proyecto.py [--n 20000] [--plazo 88]
Las tareas, sus estimaciones (semanas: optimista, probable,
pesimista), los riesgos y los costes son INVENTADOS para el ejemplo:
sustitúyelos por los de tu misión. Escribe resultados/22_proyecto.json.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import proyecto as PR  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

# id: (nombre, [predecesoras], (optimista, probable, pesimista))
TAREAS = {
    "A": ("Requisitos y SRR", [], (4, 6, 10)),
    "B": ("Diseño preliminar y PDR", ["A"], (8, 12, 20)),
    "C": ("Diseño detallado EPS", ["B"], (8, 12, 20)),
    "D": ("Diseño detallado OBC", ["B"], (8, 12, 22)),
    "E": ("Diseño detallado COM", ["B"], (8, 12, 24)),
    "F": ("Carga útil", ["B"], (12, 18, 36)),
    "G": ("CDR", ["C", "D", "E", "F"], (2, 3, 6)),
    "H": ("Fabricación y compras", ["G"], (6, 10, 20)),
    "S": ("Software de vuelo", ["G"], (16, 24, 40)),
    "I": ("FlatSat", ["H"], (6, 10, 18)),
    "J": ("Integración del modelo de vuelo", ["I"], (3, 4, 8)),
    "K": ("Ensayos ambientales", ["J"], (3, 4, 8)),
    "L": ("Un día en la vida y E2E", ["K", "S"], (2, 3, 6)),
    "M": ("Revisión de aceptación y entrega", ["L"], (1, 2, 4)),
}

# id: (riesgo, prob. 1–5, impacto 1–5, mitigación, prob., impacto)
RIESGOS = {
    "R1": ("Se van estudiantes clave", 4, 4,
           "Documentar y solapar relevos", 3, 2),
    "R2": ("Retraso del proveedor del EPS", 3, 3,
           "Pedido temprano y segundo proveedor", 2, 3),
    "R3": ("Fallo en el ensayo de vibración", 2, 4,
           "Ensayo previo del modelo de ingeniería", 1, 4),
    "R4": ("Licencia de frecuencias tardía", 3, 5,
           "Solicitud a la IARU antes de la PDR", 2, 5),
    "R5": ("Software de vuelo no listo", 4, 4,
           "Marco de código abierto y pruebas continuas", 2, 3),
    "R6": ("Falta dinero para el lanzamiento", 2, 5,
           "Programa educativo de lanzamiento", 2, 3),
}

# valor ganado en la semana 52 (euros; INVENTADO)
EVM = {"semana": 52, "bac": 150000.0, "pv": 80000.0, "ev": 64000.0,
       "ac": 76000.0}


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20000)
    ap.add_argument("--plazo", type=float, default=88.0)
    a = ap.parse_args(argv)
    pre = {t: v[1] for t, v in TAREAS.items()}
    est = {t: v[2] for t, v in TAREAS.items()}
    fin_prob, ini, holg = PR.cpm(pre, {t: e[1] for t, e in est.items()})
    fin_pert, _, _ = PR.cpm(pre, {t: PR.media_pert(e)
                                  for t, e in est.items()})
    total, indice = PR.montecarlo(pre, est, a.n,
                                  np.random.default_rng(2026))
    riesgos = {k: {"nombre": v[0], "antes": PR.exposicion(v[1], v[2]),
                   "despues": PR.exposicion(v[4], v[5]),
                   "pi": [v[1], v[2]], "pi_desp": [v[4], v[5]],
                   "mitigacion": v[3]} for k, v in RIESGOS.items()}
    res = {
        "inventado": True, "n": a.n, "plazo": a.plazo,
        "fin_probable": fin_prob, "fin_pert": fin_pert,
        "criticas": [t for t in pre if abs(holg[t]) < 1e-9],
        "holgura": holg,
        "p_plazo": float((total <= a.plazo).mean()),
        "p50": PR.percentil(total, 50), "p80": PR.percentil(total, 80),
        "p95": PR.percentil(total, 95), "media": float(total.mean()),
        "indice_criticidad": indice, "riesgos": riesgos,
        "evm": {**EVM, **PR.valor_ganado(EVM["pv"], EVM["ev"],
                                         EVM["ac"], EVM["bac"])},
        "muestras": np.round(total[:4000], 2).tolist(),
    }
    (REPO / "resultados/22_proyecto.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    print(f"camino crítico {res['criticas']}: {fin_prob:.0f} semanas "
          f"(probables); Monte Carlo: media {res['media']:.1f}, "
          f"P80 {res['p80']:.1f}; P(≤ {a.plazo:g}) = "
          f"{res['p_plazo']:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
