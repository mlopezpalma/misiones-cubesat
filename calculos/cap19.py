"""Capítulo 19 — cifras de «Propulsión».

Ecuación del cohete, gas frío ideal, propulsión eléctrica, maniobras
(misiones/propulsion.py) y el presupuesto de Δv del laboratorio
(resultados/19_presupuesto_dv.json). Imprime un JSON {clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import atmosfera as A  # noqa: E402
from misiones import cubesat as C  # noqa: E402
from misiones import propulsion as P  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

DATOS = {
    # NASA SST-SoA 2026, cap. 4, tabla 4-1 (consultada el 2026-12-10)
    "isp_gf": "40–110 s", "isp_hid": "180–285 s",
    "isp_hid_1n": "200–235 s", "isp_verde": "150–310 s",
    "isp_es": "225–3000 s", "isp_ion": "500–3000 s",
    "isp_hall": "200–1920 s",
    "f_gf": "10 µN – 3,6 N", "f_es": "20 µN – 20 mN",
    "f_ion": "0,1–20 mN", "f_hall": "0,25–55 mN",
    # Masse et al., NASA NTRS 20170001286
    "verde_isp": "5 %", "verde_rho": "46 %", "verde_disp": "50 %",
    # NASA, GPIM
    "gpim_lanz": "25 de junio de 2019",
}
r = dict(DATOS)
r["g0"] = con(P.G0, "m/s²", 5)

# --- gas frío -------------------------------------------------------------
M_N2 = 0.0280134
for t in (293.0,):
    r["ve_n2_inf"] = con(P.v_salida_ideal(1.4, M_N2, t), "m/s", 0)
    r["isp_n2_inf"] = con(P.isp_ideal(1.4, M_N2, t), "s", 0)
    r["isp_n2_100"] = con(P.isp_ideal(1.4, M_N2, t, 0.01), "s", 0)
r["isp_n2_frio"] = con(P.isp_ideal(1.4, M_N2, 250.0, 0.01), "s", 0)
r["isp_he"] = con(P.isp_ideal(5 / 3, 0.0040026, 293.0, 0.01), "s", 0)
r["isp_n2_caliente"] = con(P.isp_ideal(1.4, M_N2, 600.0, 0.01), "s", 0)
rho200 = P.masa_gas(200e5, 1.0, M_N2, 293.0)
r["rho_n2_200"] = con(rho200, "kg/m³", 0)
r["rho_n2_200_l"] = con(rho200 / 1e3, "kg/L", 2)
r["masa_05l"] = con(P.masa_gas(200e5, 0.5e-3, M_N2, 293.0) * 1e3, "g",
                    0)
r["dv_05l_4kg"] = con(P.delta_v(P.isp_ideal(1.4, M_N2, 293.0, 0.01),
                                4.0, 4.0 - P.masa_gas(200e5, 0.5e-3,
                                                      M_N2, 293.0)),
                      "m/s", 1)

# --- ecuación del cohete --------------------------------------------------
ISP = {"gf": P.isp_ideal(1.4, M_N2, 293.0, 0.01), "verde": 231.0,
       "es": 1500.0}
r["isp_lab_gf"] = con(ISP["gf"], "s", 1)
for k, isp in ISP.items():
    r[f"ve_{k}"] = con(P.G0 * isp, "m/s", 0)
    for dv in (50.0, 300.0):
        m = P.masa_propulsante(dv, isp, 4.0)
        r[f"mp_{k}_{int(dv)}"] = con(m * 1e3, "g", 0)
        r[f"fr_{k}_{int(dv)}"] = pc(m / 4.0, 1)
r["vol_gf_50"] = con(P.masa_propulsante(50.0, ISP["gf"], 4.0)
                    / (rho200 / 1e3), "L", 2)
r["fr_verde_350"] = pc(P.masa_propulsante(
    P.dv_arrastre_anual(350, A.coef_balistico(
        4.0, C.FORMATOS["3U"].superficie_m2 / 4), "medio") * 3,
    231.0, 4.0) / 4.0, 0)
# verde frente a hidracina (densidad 1,0 kg/L, hipótesis redonda)
r["isp_hid_hip"] = con(220.0, "s", 0)
r["isp_verde_hip"] = con(220.0 * 1.05, "s", 0)
r["rho_verde_hip"] = con(1.0 * 1.46, "kg/L", 2)

# --- eléctrica -------------------------------------------------------------
for isp in (500.0, 1500.0, 3000.0):
    f = P.empuje_electrico(10.0, isp, 0.4)
    r[f"f10w_{int(isp)}"] = con(f * 1e3, "mN", 2)
    r[f"t50_{int(isp)}"] = con(P.tiempo_maniobra(50.0, 4.0, f) / 86400,
                               "días", 1)
    r[f"mp50_{int(isp)}"] = con(P.masa_propulsante(50.0, isp, 4.0) * 1e3,
                                "g", 1)
r["a_es"] = es(P.empuje_electrico(10.0, 1500.0, 0.4) / 4.0 * 1e6, 0) \
    + " µm/s²"

# --- maniobras ---------------------------------------------------------
b3u = A.coef_balistico(4.0, C.FORMATOS["3U"].superficie_m2 / 4)
r["b_3u"] = con(b3u, "kg/m²", 1)
r["area_3u"] = con(C.FORMATOS["3U"].superficie_m2 / 4 * 1e4, "cm²", 0)
for h in (350, 450, 550):
    for esc in ("bajo", "medio", "alto"):
        r[f"dva_{h}_{esc}"] = con(P.dv_arrastre_anual(h, b3u, esc),
                                  "m/s", 1)
r["dv_450_550"] = con(P.dv_hohmann(450, 550), "m/s", 1)
r["dv_100km_por"] = con(P.dv_hohmann(450, 550), "m/s", 0)
r["v450"] = con(P.v_circular(450) / 1e3, "km/s", 3)
# evasión con Clohessy-Wiltshire
n450 = math.sqrt(P.MU / (P.R_T + 450) ** 3)
t_orb = 2 * math.pi / n450
r["t_orb"] = con(t_orb / 60, "min", 1)
for dv in (0.1, 1.0):
    x, y = P.separacion_cw(dv, 450, t_orb)
    r[f"cw_y_{str(dv).replace('.', '')}"] = con(abs(y) / 1e3, "km", 2)
    xm, _ = P.separacion_cw(dv, 450, t_orb / 2)
    r[f"cw_x_{str(dv).replace('.', '')}"] = con(xm, "m", 0)
r["dv_1km"] = con(1000 / (3 * t_orb), "m/s", 3)
r["dv_1km_mm"] = con(1000 / (3 * t_orb) * 1e3, "mm/s", 0)
# desorbitado de 550 a una altitud con vida ≤ 5 años, escenario medio
hfin = A.altitud_max(5.0, b3u, "medio")
r["h5_medio"] = con(hfin, "km", 0)
r["dv_desorb_550"] = con(P.dv_hohmann(550, hfin), "m/s", 1)
hfin_b = A.altitud_max(5.0, b3u, "bajo")
r["h5_bajo"] = con(hfin_b, "km", 0)
r["dv_desorb_550_b"] = con(P.dv_hohmann(550, hfin_b), "m/s", 1)
r["dv_perigeo_550_b"] = con(P.dv_bajar_perigeo(550, hfin_b - 50), "m/s",
                            1)
r["hp_550_b"] = con(hfin_b - 50, "km", 0)

# --- laboratorio ---------------------------------------------------------
L = json.loads((REPO / "resultados/19_presupuesto_dv.json").read_text())
r["lab_masa"] = con(L["masa"], "kg", 0)
r["lab_h"] = con(L["h"], "km", 0)
r["lab_anios"] = es(L["anios"], 0)
r["lab_margen"] = pc(L["margen"], 0)
r["lab_pel"] = con(L["p_elec"], "W", 0)
for e, v in L["escenarios"].items():
    r[f"lab_{e}_mant"] = con(v["mantenimiento"], "m/s", 1)
    r[f"lab_{e}_des"] = con(v["desorbitado"], "m/s", 1)
    r[f"lab_{e}_h5"] = con(v["h_desorbitado"], "km", 0)
    r[f"lab_{e}_ev"] = con(v["evasion"], "m/s", 0)
    r[f"lab_{e}_tot"] = con(v["total"], "m/s", 0)
    for t, f in v["propulsores"].items():
        k = {"gas frío N₂": "gf", "monopropulsante verde": "verde",
             "electrospray": "es"}[t]
        r[f"lab_{e}_{k}_g"] = con(f["masa_kg"] * 1e3, "g", 0)
        r[f"lab_{e}_{k}_l"] = (con(f["vol_l"], "L", 2) if f["vol_l"] >= 0.1
                               else con(f["vol_l"] * 1e3, "mL", 0))
        if "horas" in f:
            r[f"lab_{e}_{k}_h"] = con(f["horas"], "h", 0)
            r[f"lab_{e}_{k}_mn"] = con(f["empuje_mn"], "mN", 2)
r["lab_vol_3u"] = con(C.FORMATOS["3U"].volumen_l, "L", 2)

# --- ejercicios ---------------------------------------------------------
r["e1_dv"] = con(P.delta_v(ISP["gf"], 4.0, 3.7), "m/s", 1)
r["e1_dv_verde"] = con(P.delta_v(231.0, 4.0, 3.7), "m/s", 1)
for h in (350, 450, 550):
    dv3 = P.dv_arrastre_anual(h, b3u, "medio") * 3
    r[f"e5_dv3_{h}"] = con(dv3, "m/s", 0)
    r[f"e5_mp_{h}"] = con(P.masa_propulsante(dv3, 231.0, 4.0) * 1e3, "g",
                          0)
X = json.loads((REPO / "resultados/19_e11_altitud.json").read_text())
for h, pr in X.items():
    r[f"e11_{h}_dv"] = con(pr["total"], "m/s", 0)
    r[f"e11_{h}_des"] = con(pr["desorbitado"], "m/s", 1)
    r[f"e11_{h}_mant"] = con(pr["mantenimiento"], "m/s", 0)
    pv = pr["propulsores"]
    r[f"e11_{h}_verde"] = con(pv["monopropulsante verde"]["masa_kg"]
                              * 1e3, "g", 0)
    r[f"e11_{h}_gf"] = con(pv["gas frío N₂"]["masa_kg"] * 1e3, "g", 0)
    r[f"e11_{h}_es"] = con(pv["electrospray"]["masa_kg"] * 1e3, "g", 0)

# ejercicio 7 c): encendido solo de día y en la mitad de las órbitas
for isp in (500.0, 1500.0, 3000.0):
    f = P.empuje_electrico(10.0, isp, 0.4)
    r[f"e7_cal_{int(isp)}"] = con(P.tiempo_maniobra(50.0, 4.0, f)
                                  / 0.25 / 86400, "días", 0)
r["dv_1km_10"] = con(1000 / (3 * 10 * t_orb) * 1e3, "mm/s", 1)

print(json.dumps(r, ensure_ascii=False, indent=1))
