"""Capítulo 11 — cifras de «Control térmico».

Entorno radiativo (Anderson et al., 2001), acabados (Henninger, 1984),
equilibrio radiativo, factores de vista, modelo de un nodo y de N
nodos (resultados/11_modelo_termico.json, que escribe
laboratorios/11_modelo_termico.py). Imprime un JSON {clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import cubesat as C  # noqa: E402
from misiones import termico as T  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402
from misiones.orbita import R_T, periodo  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
K0 = T.K0
S0 = C.S_SOL                      # Kopp y Lean (2011)

r = {}
r["sigma"] = "5,670374419·10⁻⁸ W/(m²·K⁴)"
for caso, e in T.ENTORNO.items():
    r[f"{caso}_S"] = con(e["S"], "W/m²", 0)
    r[f"{caso}_a"] = es(e["albedo"], 2)
    r[f"{caso}_olr"] = con(e["olr"], "W/m²", 0)
# variación por la excentricidad de la órbita terrestre: e = 0,0167
# (NASA NSSDCA, «Earth Fact Sheet», consultada el 2026-12-10)
r["s_perihelio"] = con(S0 / (1 - 0.0167) ** 2, "W/m²", 0)
r["s_afelio"] = con(S0 / (1 + 0.0167) ** 2, "W/m²", 0)
r["s0"] = con(S0, "W/m²", 1)
r["olr_balance"] = con(T.olr_balance(S0, 0.3), "W/m²", 0)
r["t_tierra_ef"] = con((T.olr_balance(S0, 0.3) / T.SIGMA) ** 0.25 - K0,
                       "°C", 0)
r["t_cn"] = con(T.t_cuerpo_negro_medio(S0) - K0, "°C", 1)
r["t_cn_k"] = con(T.t_cuerpo_negro_medio(S0), "K", 1)

# acabados
for nom, (a, e) in T.ACABADOS.items():
    k = {"Pintura blanca Z-93": "z93", "Anodizado claro": "aclaro",
         "Anodizado negro": "anegro", "Aluminio sin tratar": "al",
         "Aluminio pulido": "alpul", "Oro electrodepositado": "oro"}[nom]
    r[f"{k}_a"] = es(a, 2)
    r[f"{k}_e"] = es(e, 2)
    r[f"{k}_ae"] = es(a / e, 2)
    # placa al sol, cara posterior aislada: α·S = ε·σ·T⁴
    tp = (a * S0 / (e * T.SIGMA)) ** 0.25
    r[f"{k}_tplaca"] = con(tp - K0, "°C", 0)
    r[f"{k}_tplaca_k"] = con(tp, "K", 0)
    # cuerpo que gira lejos de la Tierra: T = 278·(α/ε)^¼
    r[f"{k}_tgiro"] = con(T.t_cuerpo_negro_medio(S0) * (a / e) ** 0.25
                          - K0, "°C", 0)
r["alfa_cel"] = es(T.ALFA_CELULA, 2)
r["eps_cel"] = es(T.EPS_CELULA, 2)

# factores de vista a 500 km
h = 500.0
r["rho_t"] = con(math.degrees(T.rho_tierra(h)), "°", 1)
r["f_nadir"] = es(T.f_placa_tierra(h, 0), 3)
r["f_lado"] = es(T.f_placa_tierra(h, 90), 3)
r["f_45"] = es(T.f_placa_tierra(h, 45), 3)
r["f_medio"] = es(T.f_medio_tierra(h), 3)
r["f_nadir_2000"] = es(T.f_placa_tierra(2000, 0), 3)
r["torb"] = con(periodo(R_T + h) / 60, "min", 1)

# --- laboratorio -------------------------------------------------------
L = json.loads((REPO / "resultados/11_modelo_termico.json").read_text())
u = L["un_nodo"]
r["lab_area"] = con(u["area_m2"], "m²", 4)
for caso in ("caliente", "frio"):
    r[f"un_{caso}_min"] = con(u[caso]["min_c"], "°C", 1)
    r[f"un_{caso}_max"] = con(u[caso]["max_c"], "°C", 1)
    r[f"un_{caso}_tau"] = con(u[caso]["tau_min"], "min", 0)
for nom, v in L["acabados"].items():
    k = {"Pintura blanca Z-93": "z93", "Anodizado claro": "aclaro",
         "Anodizado negro": "anegro", "Aluminio sin tratar": "al",
         "Aluminio pulido": "alpul", "Oro electrodepositado": "oro"}[nom]
    r[f"bar_{k}_cal"] = con(v["caliente"], "°C", 0)
    r[f"bar_{k}_fri"] = con(v["frio"], "°C", 0)
for caso, v in L["n_nodos"].items():
    for nom, lo, hi, me in zip(v["nodos"], v["min"], v["max"],
                               v["media"]):
        k = nom.replace("+", "p").replace("-", "m")
        r[f"n_{caso}_{k}_min"] = con(lo, "°C", 0)
        r[f"n_{caso}_{k}_max"] = con(hi, "°C", 0)
        r[f"n_{caso}_{k}_media"] = con(me, "°C", 0)
    r[f"n_{caso}_cal"] = pc(v["cal_frac"], 0)
P_CAL = 1.0
f_cal = L["n_nodos"]["frio"]["cal_frac"]
r["cal_p"] = con(P_CAL, "W", 1)
r["cal_media"] = con(P_CAL * f_cal, "W", 2)
r["cal_wh_orb"] = con(P_CAL * f_cal * periodo(R_T + h) / 3600, "Wh", 2)
r["cal_frac_seguro"] = pc(P_CAL * f_cal / 1.5, 0)
bat_hot = L["n_nodos"]["caliente"]["max"][-1]
r["margen_45"] = con(45.0 - bat_hot, "K", 1)
bat_frio = L["n_nodos"]["frio_sin_cal"]["min"][-1]
r["frio_bajo_0"] = con(-bat_frio, "K", 0)

# --- ejemplos -----------------------------------------------------------
# 11.2: un nodo, al sol en el caso caliente (anodizado negro, 5 W)
m = T.UnNodo(u["area_m2"], 4.0, 900.0, *T.ACABADOS["Anodizado negro"],
             q_int_w=5.0, beta_deg=0.0, caso="caliente")
e = T.ENTORNO["caliente"]
a_, ep = T.ACABADOS["Anodizado negro"]
fm = T.f_medio_tierra(h)
q_sol = a_ * e["S"] * u["area_m2"] / 4
q_alb = a_ * e["albedo"] * e["S"] * fm * u["area_m2"]
q_ir = ep * e["olr"] * fm * u["area_m2"]
r["ej2_qsol"] = con(q_sol, "W", 1)
r["ej2_qalb"] = con(q_alb, "W", 1)
r["ej2_qir"] = con(q_ir, "W", 1)
r["ej2_qint"] = con(5.0, "W", 1)
qt = q_sol + q_alb + q_ir + 5.0
r["ej2_qtot"] = con(qt, "W", 1)
r["ej2_tsol"] = con(T.t_equilibrio(qt, ep, u["area_m2"]) - K0, "°C", 0)
q_som = q_ir + 5.0
r["ej2_tsom"] = con(T.t_equilibrio(q_som, ep, u["area_m2"]) - K0, "°C",
                    0)
r["ej2_tau"] = con(m.tau_s(273.15 + 20) / 60, "min", 0)
r["ej2_c"] = con(4.0 * 900.0, "J/K", 0)

# 11.3: calentador de batería
G_BAT = 0.02
r["ej3_g"] = con(G_BAT, "W/K", 2)
g_rad = 4 * T.SIGMA * 0.5 * 0.01 * (273.15 - 10) ** 3
r["ej3_grad"] = con(g_rad, "W/K", 3)
g_tot = G_BAT + g_rad
dt = 5.0 - L["n_nodos"]["frio"]["min"][-2]
r["ej3_dt"] = con(dt, "K", 0)
r["ej3_p"] = con(g_tot * dt, "W", 2)
r["ej3_gtot"] = con(g_tot, "W/K", 3)
r["ej3_telec"] = con(L["n_nodos"]["frio"]["min"][-2], "°C", 0)

# --- MLI ideal: n pantallas de emisividad ε entre dos superficies de ε
# 1/ε_ef = (n + 1)·(2/ε − 1), con ε = 0,03 (aluminio pulido, Henninger)
for n in (0, 1, 10, 20):
    r[f"mli_{n}"] = es(1 / ((n + 1) * (2 / 0.03 - 1)), 5 if n else 4)
r["mli_ratio_10"] = es((10 + 1), 0)

# --- ejercicios ------------------------------------------------------------
# E1: placa de 10 × 10 cm, α = 0,6 y ε = 0,8, con 2 W disipados
a1, e1 = 0.6, 0.8
t1 = (a1 * S0 / (e1 * T.SIGMA)) ** 0.25
r["e1_t"] = con(t1 - K0, "°C", 0)
t1b = ((a1 * S0 * 0.01 + 2.0) / (e1 * T.SIGMA * 0.01)) ** 0.25
r["e1_tq"] = con(t1b - K0, "°C", 0)
t1c = ((a1 * S0 * 0.01 + 2.0) / (e1 * T.SIGMA * 0.02)) ** 0.25
r["e1_t2"] = con(t1c - K0, "°C", 0)
# E4: tiempo para enfriarse en el eclipse un 1U de aluminio de 1,3 kg
a4 = 6 * 0.1 * 0.1135
r["e4_area"] = con(a4, "m²", 4)
tau4 = 1.3 * 900.0 / (4 * 0.86 * T.SIGMA * a4 * 290.0 ** 3)
r["e4_tau"] = con(tau4 / 60, "min", 0)
# E5: OLR y albedo del caso frío y caliente en una placa al nadir
for caso in ("caliente", "frio"):
    e = T.ENTORNO[caso]
    fn = T.f_placa_tierra(h, 0)
    r[f"e5_{caso}_ir"] = con(e["olr"] * fn, "W/m²", 0)
    r[f"e5_{caso}_alb"] = con(e["albedo"] * e["S"] * fn, "W/m²", 0)
# E10: aislamiento de la batería (laboratorios/11_e10_aislamiento.py)
A10 = json.loads((REPO / "resultados/11_e10_aislamiento.json")
                 .read_text())
for g, v in A10.items():
    k = g.replace(".", "_")
    r[f"e10_{k}_cal"] = pc(v["cal_frac"], 0)
    r[f"e10_{k}_min"] = con(v["min_sin_cal"], "°C", 1)
    r[f"e10_{k}_max"] = con(v["max_caliente"], "°C", 1)
r["e10_grad"] = con(4 * T.SIGMA * 0.5 * 0.01 * (273.15 - 10) ** 3,
                    "W/K", 3)
# E12: pintura blanca antes y después de UV (Henninger, 1984):
# Hughson A-276, α = 0,26 y 0,44 tras 1036 ESH de UV
r["uv_a0"], r["uv_a1"] = es(0.26, 2), es(0.44, 2)
r["uv_t0"] = con((0.26 * S0 / (0.88 * T.SIGMA)) ** 0.25 - K0, "°C", 0)
r["uv_t1"] = con((0.44 * S0 / (0.88 * T.SIGMA)) ** 0.25 - K0, "°C", 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
