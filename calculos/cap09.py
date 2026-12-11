"""Capítulo 9 — cifras de «Estructura y mecanismos».

Requisitos de la CDS Rev. 14.1, propiedades del Al 6061-T6 (NIST),
frecuencias propias (fórmula, FEM y diferencias finitas), cargas
cuasiestáticas, el quemador de hilo y los resultados del laboratorio
(resultados/09_panel.json, que escribe laboratorios/09_panel.py).
Imprime un JSON {clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import estructura as E  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
G0 = 9.80665

DATOS = {
    # CDS Rev. 14.1, § 2.2.5-2.2.14 y 2.4.4
    "rail_ancho": E.RAIL_ANCHO_MIN_MM, "rail_rug": E.RAIL_RUGOSIDAD_MAX_UM,
    "rail_radio": E.RAIL_RADIO_MIN_MM, "muelle_f": E.MUELLE_SEP_FMAX_N,
    "muelle_c": E.MUELLE_SEP_CARRERA_MM, "espera": E.ESPERA_DESPLIEGUE_MIN,
    # NASA LSP-REQ-317.01 Rev. B (30 ene 2014), § 6.3.15
    "lsp_f": 120,
    # Dyneema: 144-152 °C (folleto técnico de DSM) [S]
    "dyneema_lo": 144, "dyneema_hi": 152,
}

r = {}
r["rail_ancho"] = con(DATOS["rail_ancho"], "mm", 1)
r["rail_rug"] = con(DATOS["rail_rug"], "µm", 1)
r["rail_radio"] = con(DATOS["rail_radio"], "mm", 0)
r["muelle_f"] = con(DATOS["muelle_f"], "N", 1)
r["muelle_c"] = con(DATOS["muelle_c"], "mm", 1)
r["espera"] = f"{DATOS['espera']} min"
r["lsp_f"] = f"{DATOS['lsp_f']} Hz"
r["dyneema"] = f"{DATOS['dyneema_lo']} y {DATOS['dyneema_hi']} °C"

# --- material -------------------------------------------------------
M = E.AL6061
r["al_E"] = con(M.E / 1e9, "GPa", 1)
r["al_rho"] = con(M.rho / 1e3, "g/cm³", 2)
r["al_nu"] = es(M.nu, 2)
r["al_alfa"] = con(M.alfa * 1e6, "µm/(m·K)", 1)
r["al_k"] = con(M.k, "W/(m·K)", 0)
r["al_cp"] = con(M.cp, "J/(kg·K)", 0)
r["al_sy"] = con(M.sy / 1e6, "MPa", 0)
r["al_esp"] = con(M.E / M.rho / 1e6, "MN·m/kg", 1)
r["al_E_100K"] = con(E.al6061_E(100.0) / 1e9, "GPa", 1)
r["al_E_sube"] = pc(E.al6061_E(100.0) / M.E - 1, 1)

# dilatación de un raíl de 3U con 60 K de diferencia
L3, DT = 340.5e-3, 60.0
r["dil_L"] = con(L3 * 1e3, "mm", 1)
r["dil_dT"] = con(DT, "K", 0)
r["dil_um"] = con(M.alfa * L3 * DT * 1e6, "µm", 0)

# --- un grado de libertad: transmisibilidad ------------------------
ZETA = 0.05


def transm(rr, z=ZETA):
    return math.sqrt((1 + (2 * z * rr) ** 2)
                     / ((1 - rr * rr) ** 2 + (2 * z * rr) ** 2))


r["zeta"] = pc(ZETA, 0)
r["q_res"] = es(transm(1.0), 1)
r["q_12"] = es(1 / (2 * ZETA), 0)
r["tr_05"] = es(transm(0.5), 2)
r["tr_2"] = es(transm(2.0), 2)
r["tr_rmin"] = es(math.sqrt(2), 2)
# 3U sobre una interfaz de rigidez k que da 120 Hz
k120 = 6.0 * (2 * math.pi * 120) ** 2
r["k_120"] = con(k120 / 1e6, "MN/m", 2)

# --- coeficientes de la viga en voladizo ----------------------------
bl = E.BETA_L_VOLADIZO
r["bl1"], r["bl2"], r["bl3"] = (es(b, 4) for b in bl)
r["c1"] = es(bl[0] ** 2, 3)
r["c2"] = es(bl[1] ** 2, 2)
r["f2_f1"] = es((bl[1] / bl[0]) ** 2, 2)
# un elemento: λ = ω²·m·L⁴/EI
k1 = np.array([[12.0, -6.0], [-6.0, 4.0]])
m1 = np.array([[156.0, -22.0], [-22.0, 4.0]]) / 420
w2, _ = E.autovalores_generalizados(k1, m1, 2)
c_fem1 = math.sqrt(w2[0])
r["c1_fem1"] = es(c_fem1, 3)
r["err_fem1"] = pc(c_fem1 / bl[0] ** 2 - 1, 2)
r["lam_fem1"] = es(w2[0], 2)
r["c2_fem1"] = es(math.sqrt(w2[1]), 1)
r["err2_fem1"] = pc(math.sqrt(w2[1]) / bl[1] ** 2 - 1, 0)

# --- laboratorio ----------------------------------------------------
LAB = json.loads((REPO / "resultados/09_panel.json").read_text())
L_, B_, H_ = LAB["panel_m"]
r["lab_dim"] = (f"{es(L_ * 1e3, 1)} × {es(B_ * 1e3, 1)} × "
                f"{es(H_ * 1e3, 1)} mm")
r["lab_masa"] = con(LAB["masa_kg"] * 1e3, "g", 0)
m_cel = LAB["masa_kg"] - M.rho * L_ * B_ * H_
r["lab_m_cel"] = con(m_cel * 1e3, "g", 1)
r["lab_m_al"] = con(M.rho * L_ * B_ * H_ * 1e3, "g", 1)
r["lab_mlin"] = con(LAB["m_lin"], "kg/m", 3)
r["lab_ei"] = con(LAB["ei"], "N·m²", 3)
p, d = LAB["plegado"], LAB["desplegado"]
r["lab_f_placa"] = con(p["f_placa_hz"], "Hz", 0)
r["lab_f_dos"] = con(p["f_dos_apoyos_hz"], "Hz", 1)
for n, f in p["fd_hz"].items():
    r[f"lab_fd_{n}"] = con(f, "Hz", 1)
    r[f"lab_fd_{n}_err"] = pc(f / p["f_placa_hz"] - 1, 1)
r["lab_f_vol"] = con(d["f_analitica_hz"][0], "Hz", 2)
r["lab_f_vol2"] = con(d["f_analitica_hz"][1], "Hz", 1)
r["lab_f_vol3"] = con(d["f_analitica_hz"][2], "Hz", 0)
for n, f in d["fem_hz"].items():
    r[f"lab_fem_{n}"] = con(f[0], "Hz", 3)
    r[f"lab_fem_{n}_err"] = pc(f[0] / d["f_analitica_hz"][0] - 1, 3)
    r[f"lab_fem2_{n}_err"] = pc(f[1] / d["f_analitica_hz"][1] - 1, 2)
bis = d["bisagra_hz"]
for k in ("0.1", "1", "10", "1000"):
    r[f"lab_bis_{k.replace('.', '_')}"] = con(bis[k], "Hz", 2)
r["lab_bis_1_caida"] = pc(1 - bis["1"] / d["f_analitica_hz"][0], 0)
for hm, v in LAB["espesores_mm"].items():
    kk = hm.replace(".", "_")
    r[f"lab_h{kk}_pleg"] = con(v["plegado"], "Hz", 0)
    r[f"lab_h{kk}_desp"] = con(v["desplegado"], "Hz", 1)
    r[f"lab_h{kk}_masa"] = con(v["masa_kg"] * 1e3, "g", 0)
r["lab_ratio_1_2"] = es(LAB["espesores_mm"]["2.0"]["desplegado"]
                        / LAB["espesores_mm"]["1.0"]["desplegado"], 2)

# --- ejemplo 9.1: panel sujeto en sus extremos, 15 g ----------------
N_G, FS = 15.0, 1.25            # valores de ejemplo, no de un lanzador
q = LAB["m_lin"] * N_G * G0     # N/m
mf = q * L_ ** 2 / 8
sig = E.tension_viga(mf, H_, B_)
r["ej1_ng"] = es(N_G, 0) + " g"
r["ej1_fs"] = es(FS, 2)
r["ej1_q"] = con(q, "N/m", 1)
r["ej1_m"] = con(mf, "N·m", 3)
r["ej1_sig"] = con(sig / 1e6, "MPa", 1)
r["ej1_ms"] = es(E.margen_seguridad(M.sy, sig, FS), 2)
# dos sujeciones más, en los tercios: vano de L/3
sig3 = E.tension_viga(q * (L_ / 3) ** 2 / 8, H_, B_)
r["ej1_sig3"] = con(sig3 / 1e6, "MPa", 1)
f3 = math.pi * math.sqrt(LAB["ei"] / (LAB["m_lin"] * (L_ / 3) ** 4)) / 2
r["ej1_f3"] = con(f3, "Hz", 0)
r["ej1_f_ratio"] = es(f3 / p["f_dos_apoyos_hz"], 0)

# --- ejemplo 9.3: quemador (valores de ejemplo, no de un componente) -
C_Q, G_Q, T0, TF = 0.02, 0.004, -20.0, 152.0
r["q_c"] = con(C_Q, "J/K", 2)
r["q_g"] = con(G_Q, "W/K", 3)
r["q_t0"] = con(T0, "°C", 0)
r["q_tf"] = con(TF, "°C", 0)
r["q_dt"] = con(TF - T0, "K", 0)
for pw in (1.0, 0.5, 2.0):
    dtf, tau, tt = E.quemador(pw, C_Q, G_Q, TF - T0)
    k = es(pw, 1).replace(",", "_")
    r[f"q_{k}_dtf"] = con(dtf, "K", 0)
    r[f"q_{k}_t"] = "nunca" if math.isinf(tt) else con(tt, "s", 1)
r["q_tau"] = con(C_Q / G_Q, "s", 1)
r["q_pmin"] = con(G_Q * (TF - T0), "W", 2)
r["q_energia_1"] = con(1.0 * E.quemador(1.0, C_Q, G_Q, TF - T0)[2], "J",
                       1)
r["q_dt_adiab"] = con(1.0 * E.quemador(1.0, C_Q, G_Q, TF - T0)[2]
                      / C_Q, "K", 0)
r["q_t_adiab"] = con(C_Q * (TF - T0) / 1.0, "s", 2)

# --- ejercicios -------------------------------------------------------
# E1: 6U de 12 kg, 120 Hz
r["e1_k"] = con(12.0 * (2 * math.pi * 120) ** 2 / 1e6, "MN/m", 2)
# E3: raíl de 2U, ΔT = 80 K
r["e3_dl"] = con(M.alfa * 227.0e-3 * 80 * 1e6, "µm", 0)
# E5: placa 100 × 100 × 1,5 mm apoyada, sin masa extra
r["e5_f"] = con(E.f_placa_apoyada(0.1, 0.1, 1.5e-3), "Hz", 0)
r["e5_f12"] = con(E.f_placa_apoyada(0.1, 0.1, 1.5e-3, m=1, n=2), "Hz",
                  0)
# con 60 g de componentes repartidos sobre los 100 cm²: 6 kg/m²
r["e5_fmasa"] = con(E.f_placa_apoyada(0.1, 0.1, 1.5e-3,
                                      masa_extra=6.0), "Hz", 0)
r["e5_mplaca"] = con(2700 * 0.01 * 1.5e-3 * 1e3, "g", 1)
# E6: antena de cinta, voladizo 0,17 m, EI 0,02 N·m², 0,02 kg/m
ei6, m6, l6 = 0.02, 0.02, 0.17
r["e6_f"] = con(E.f_voladizo(l6, ei6, m6), "Hz", 2)
r["e6_f2"] = con(E.f_voladizo(2 * l6, ei6, m6), "Hz", 2)
# E7: margen con 20 g y FS 1,4
q7 = LAB["m_lin"] * 20 * G0
s7 = E.tension_viga(q7 * L_ ** 2 / 8, H_, B_)
r["e7_sig"] = con(s7 / 1e6, "MPa", 1)
r["e7_ms"] = es(E.margen_seguridad(M.sy, s7, 1.4), 2)
r["e7_hmin"] = con(math.sqrt(6 * q7 * L_ ** 2 / 8 * 1.4 / (B_ * M.sy))
                   * 1e3, "mm", 2)

# E9: resistencia de 10 Ω con 8,4 V y 6,0 V
for v in (8.4, 6.0):
    k = es(v, 1).replace(",", "_")
    pw = v * v / 10.0
    r[f"e9_p_{k}"] = con(pw, "W", 2)
    r[f"e9_t_{k}"] = con(E.quemador(pw, C_Q, G_Q, TF - T0)[2], "s", 2)
# E10: masa de 15 g en la punta del panel desplegado
MP = 0.015
f_tip = [float(E.fem_voladizo(L_, LAB["ei"], LAB["m_lin"], n,
                              m_punta=MP)[0]) for n in (1, 2, 4, 16)]
k_tip = 3 * LAB["ei"] / L_ ** 3
f_ray = math.sqrt(k_tip / (MP + 33 / 140 * LAB["m_lin"] * L_)) / (
    2 * math.pi)
r["e10_mp"] = con(MP * 1e3, "g", 0)
r["e10_f16"] = con(f_tip[-1], "Hz", 2)
r["e10_f1"] = con(f_tip[0], "Hz", 2)
r["e10_ray"] = con(f_ray, "Hz", 2)
r["e10_k"] = con(k_tip, "N/m", 1)
r["e10_dif"] = pc(f_ray / f_tip[-1] - 1, 2)
r["e10_mviga"] = con(LAB["m_lin"] * L_ * 1e3, "g", 0)
r["e10_caida"] = pc(1 - f_tip[-1] / d["f_analitica_hz"][0], 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
