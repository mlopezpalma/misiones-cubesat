"""Ejercicio 19.11: el presupuesto de Δv frente a la altitud de la
misión, con el escenario de actividad solar alta.

Reutiliza presupuesto() y propulsores() de 19_presupuesto_dv.py.
Escribe resultados/19_e11_altitud.json.
"""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
spec = importlib.util.spec_from_file_location(
    "lab19", REPO / "laboratorios/19_presupuesto_dv.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)

res = {}
for h in (350.0, 450.0, 550.0):
    lab.H = h
    pr = lab.presupuesto("alto")
    pr["propulsores"] = lab.propulsores(pr["total"])
    res[str(int(h))] = pr
(REPO / "resultados/19_e11_altitud.json").write_text(
    json.dumps(res, indent=1, ensure_ascii=False))
for h, pr in res.items():
    print(f"{h} km: Δv {pr['total']:.0f} m/s, verde "
          f"{pr['propulsores']['monopropulsante verde']['masa_kg']:.3f}"
          " kg")
