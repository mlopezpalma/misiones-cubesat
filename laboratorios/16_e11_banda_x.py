"""Ejercicio 16.11: añadir al laboratorio una bajada en banda X.

Reutiliza preparar() y margen() de 16_balance.py con un cuarto enlace
(HIPÓTESIS del libro): 8200 MHz, 2 W, antena de parche de 10 dBi,
parábola de 2,4 m, 10 Mbit/s en BPSK y 3 dB de pérdida por lluvia.
Escribe resultados/16_e11_banda_x.json.
"""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
spec = importlib.util.spec_from_file_location(
    "lab16", REPO / "laboratorios/16_balance.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)

X = dict(f_hz=8200.0e6, p_tx_w=2.0, g_tx_dbi=10.0, perd_tx_db=1.0,
         g_rx_dbi=None, diam_m=2.4, t_ant=120.0, nf_db=1.0,
         linea_db=0.2, rb=10.0e6, mod="bpsk", ber=1e-6,
         perd_impl_db=2.0, perd_atm_db=3.0, perd_pol_db=0.5,
         perd_apunt_db=1.0)

p = lab.preparar(X)
res = {e: lab.margen(p, e) for e in (5.0, 30.0, 90.0)}
util, total = lab.paso_util(p, 45.0)
out = {"g_rx_dbi": p["g_rx_dbi"], "t_sis": p["t_sis"],
       "balance": {str(int(k)): v for k, v in res.items()},
       "paso45_util_s": util, "paso45_total_s": total,
       "paso45_mbit": p["rb"] * util / 1e6}
(REPO / "resultados/16_e11_banda_x.json").write_text(
    json.dumps(out, indent=1, ensure_ascii=False))
print({k: round(v["margen_db"], 1) for k, v in out["balance"].items()},
      round(util), "s")
