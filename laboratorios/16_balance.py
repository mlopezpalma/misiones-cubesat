"""Laboratorio 16: balance de enlace de bajada y de subida de tu misión.

Uso: python laboratorios/16_balance.py
Tres enlaces de una misión de ejemplo a 500 km (todos los parámetros
son HIPÓTESIS del libro, no de un equipo real): bajada en UHF de
aficionado, subida en VHF de aficionado y bajada en banda S de
operaciones espaciales. Calcula el margen frente a la elevación, el
tiempo útil de un paso y los datos que baja. Cambia ENLACES para
tu misión. Escribe resultados/16_balance.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import enlace as E  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
H_KM = 500.0          # altitud de la órbita circular
MARGEN_MIN = 3.0      # dB: margen mínimo de diseño (hipótesis)
EL_MIN = 5.0          # ° : elevación mínima por obstáculos

ENLACES = {
    "uhf_bajada": dict(   # 435-438 MHz, aficionados por satélite
        f_hz=437.0e6, p_tx_w=1.0, g_tx_dbi=0.0, perd_tx_db=0.5,
        g_rx_dbi=14.0, t_ant=300.0, nf_db=1.0, linea_db=0.3,
        rb=9600, mod="fsk_nc", ber=1e-5, perd_impl_db=2.0,
        perd_atm_db=1.0, perd_pol_db=3.0, perd_apunt_db=1.0),
    "vhf_subida": dict(   # 145,8-146 MHz, aficionados por satélite
        f_hz=145.9e6, p_tx_w=50.0, g_tx_dbi=12.0, perd_tx_db=2.0,
        g_rx_dbi=0.0, t_ant=290.0, nf_db=3.0, linea_db=1.0,
        rb=1200, mod="fsk_nc", ber=1e-5, perd_impl_db=3.0,
        perd_atm_db=1.0, perd_pol_db=3.0, perd_apunt_db=1.0),
    "s_bajada": dict(     # 2200-2290 MHz, operaciones espaciales
        f_hz=2250.0e6, p_tx_w=1.0, g_tx_dbi=6.0, perd_tx_db=1.0,
        g_rx_dbi=None, diam_m=2.4, t_ant=100.0, nf_db=0.8,
        linea_db=0.2, rb=2.0e6, mod="bpsk", ber=1e-6,
        perd_impl_db=2.0, perd_atm_db=0.5, perd_pol_db=0.5,
        perd_apunt_db=1.0),
}


def preparar(p):
    """Completa G_rx (parábola si falta), T_sis y Eb/N₀ requerida."""
    p = dict(p)
    if p["g_rx_dbi"] is None:
        p["g_rx_dbi"] = float(E.ganancia_parabola(p["diam_m"],
                                                  p["f_hz"]))
    p["t_sis"] = float(E.t_sistema(p["t_ant"], p["nf_db"],
                                   p["linea_db"]))
    p["ebn0_req"] = E.ebn0_requerida(p["ber"], p["mod"])
    return p


def margen(p, el):
    return E.balance(p["f_hz"], p["p_tx_w"], p["g_tx_dbi"], H_KM, el,
                     p["g_rx_dbi"], p["t_sis"], p["rb"], p["ebn0_req"],
                     p["perd_tx_db"], p["perd_atm_db"],
                     p["perd_pol_db"], p["perd_apunt_db"],
                     p["perd_impl_db"])


def paso_util(p, el_max):
    """Segundos del paso con margen ≥ MARGEN_MIN y ε ≥ EL_MIN."""
    t, el, _, _ = E.paso(H_KM, el_max, EL_MIN)
    m = np.array([margen(p, e)["margen_db"] for e in el])
    ok = m >= MARGEN_MIN
    dt = t[1] - t[0]
    return float(ok.sum() * dt), float(t[-1] - t[0])


def main():
    res = {"h_km": H_KM, "margen_min_db": MARGEN_MIN, "el_min": EL_MIN,
           "elevaciones": list(range(5, 91, 5)), "enlaces": {}}
    for nombre, p0 in ENLACES.items():
        p = preparar(p0)
        filas = {e: margen(p, e) for e in (EL_MIN, 30.0, 90.0)}
        curva = [margen(p, e)["margen_db"] for e in res["elevaciones"]]
        util45, total45 = paso_util(p, 45.0)
        res["enlaces"][nombre] = {
            "parametros": {k: v for k, v in p.items()},
            "balance": {str(int(e)): f for e, f in filas.items()},
            "margen_curva": curva,
            "paso45_util_s": util45, "paso45_total_s": total45,
            "paso45_mbit": E.volumen_paso(p["rb"], util45) / 1e6,
            "doppler_max_hz": E.doppler_max(p["f_hz"], H_KM),
        }
    salida = REPO / "resultados/16_balance.json"
    salida.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    for n, r in res["enlaces"].items():
        b = r["balance"]
        print(f"{n:11s} margen a 5°: {b['5']['margen_db']:6.1f} dB, "
              f"a 90°: {b['90']['margen_db']:6.1f} dB; paso de 45°: "
              f"{r['paso45_util_s']:4.0f} s útiles")
    return 0


if __name__ == "__main__":
    sys.exit(main())
