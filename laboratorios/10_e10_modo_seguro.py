"""Ejercicio 10.10: consumo máximo del modo seguro que cierra el
balance durante tres días con el satélite girando, β = 0, al final
y al principio de la vida. Escribe resultados/10_e10_modo_seguro.json.
"""
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from misiones import energia as P  # noqa: E402

lab = importlib.import_module("10_balance_energia")
REPO = Path(__file__).resolve().parents[1]


def cierra(p_w, fluencia, dias=3):
    """¿Termina el último día con la misma carga que el anterior (a la
    misma hora) y sin bajar nunca del 20 %?"""
    mis = P.Mision(h_km=lab.H_KM, beta_deg=0.0, bateria=lab.BATERIA,
                   p_luz_w=lab.generacion(False, fluencia=fluencia))
    t, soc, _, _ = P.simular(mis, lambda k, u, s: p_w, 15 * dias)
    n = len(soc) // dias                 # pasos por día
    return soc.min() > 0.2 and soc[-1] >= soc[-1 - n] - 1e-4


def p_max(fluencia, lo=0.5, hi=8.0):
    for _ in range(30):              # bisección sobre el consumo
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if cierra(mid, fluencia) else (lo, mid)
    return lo


res = {"fin": p_max(lab.FLUENCIA_FIN), "principio": p_max(0.0),
       "p_seguro": lab.P_SEGURO}
(REPO / "resultados/10_e10_modo_seguro.json").write_text(
    json.dumps(res, indent=1))
print({k: round(v, 3) for k, v in res.items()})
