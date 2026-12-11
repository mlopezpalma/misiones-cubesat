"""Ejercicio 18.11: la SNR del agua frente al ángulo cenital del Sol,
con el tiempo de integración ajustado para no saturar con la nieve.

Reutiliza disenar() de 18_camara.py con la apertura de 90 mm.
Escribe resultados/18_e11_sol.json.
"""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
spec = importlib.util.spec_from_file_location(
    "lab18", REPO / "laboratorios/18_camara.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)

res = {}
for zen in (30.0, 60.0, 80.0):
    m = dict(lab.MISION, zenit_sol=zen)
    op = lab.disenar(m, lab.DETECTOR, [90.0])["opciones"][0]
    res[str(int(zen))] = {"t_ajuste_s": op["t_ajuste_s"],
                          "snr_agua": op["snr_ajuste"]["0.05"],
                          "snr_nieve": op["snr_ajuste"]["0.6"]}
(REPO / "resultados/18_e11_sol.json").write_text(json.dumps(res,
                                                            indent=1))
for z, v in res.items():
    print(f"θs = {z}°: t = {v['t_ajuste_s'] * 1e3:.2f} ms, "
          f"SNR agua {v['snr_agua']:.0f}")
