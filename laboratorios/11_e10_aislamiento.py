"""Ejercicio 11.10: aislamiento de la batería. Caso frío y caliente
con varias conductancias de los soportes de la batería.
Escribe resultados/11_e10_aislamiento.json."""
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
lab = importlib.import_module("11_modelo_termico")
REPO = Path(__file__).resolve().parents[1]

res = {}
for g in (0.005, 0.01, 0.02, 0.05):
    fr = lab.ultima_orbita(lab.modelo("frio", g_bat=g))
    sc = lab.ultima_orbita(lab.modelo("frio", calentador=False,
                                      g_bat=g))
    ca = lab.ultima_orbita(lab.modelo("caliente", g_bat=g))
    res[g] = {"cal_frac": fr["cal_frac"], "min_sin_cal": sc["min"][-1],
              "max_caliente": ca["max"][-1]}
    print(f"G = {g:.3f} W/K: calentador {100 * fr['cal_frac']:.0f} %, "
          f"sin él {sc['min'][-1]:.1f} °C, caliente "
          f"{ca['max'][-1]:.1f} °C")
(REPO / "resultados/11_e10_aislamiento.json").write_text(
    json.dumps(res, indent=1))
