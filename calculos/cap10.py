"""Capítulo 10 — cifras de «Energía (EPS)».

Célula AZUR 3G30-Advanced (6x12) con su vidrio: temperatura,
degradación y modelo de un diodo; MPPT frente a conexión directa;
batería de celdas LG MJ1; eclipses; y los resultados del laboratorio
(resultados/10_balance_energia.json). Imprime un JSON {clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import energia as P  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402
from misiones.geometria import beta_critico, fraccion_eclipse  # noqa: E402
from misiones.orbita import R_T, periodo  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
KB_Q = 8.617333262e-5          # V/K, k/q (CODATA, exacta desde 2019)

r = {}
# --- la célula ------------------------------------------------------
r["cel_area"] = con(P.AREA_CELULA_M2 * 1e4, "cm²", 2)
r["s_hoja"] = con(P.S_HOJA, "W/m²", 0)
for flu, (voc, isc, vmp, imp, eta) in P.CIC_6X12.items():
    k = {0.0: "bol", 5e13: "5e13", 2.5e14: "2_5e14", 5e14: "5e14",
         1e15: "1e15", 1e16: "1e16"}[flu]
    r[f"cic_{k}_voc"] = con(voc, "mV", 0)
    r[f"cic_{k}_isc"] = con(isc, "mA", 0)
    r[f"cic_{k}_vmp"] = con(vmp, "mV", 0)
    r[f"cic_{k}_imp"] = con(imp, "mA", 0)
    r[f"cic_{k}_eta"] = con(eta, "%", 1)
    r[f"cic_{k}_p"] = con(vmp * imp / 1e6, "W", 3)
    r[f"cic_{k}_ret"] = pc(vmp * imp / (2400 * 1170), 1)
bol = P.celula()
r["cel_ff"] = es(bol.ff, 3)
r["cel_p_eta"] = con(P.S_HOJA * P.AREA_CELULA_M2 * 0.288, "W", 3)
dv, di, dvmp, dimp = P.COEF_T[0.0]
r["dvoc"] = con(dv, "mV/°C", 1)
r["disc"] = con(di, "mA/°C", 2)
r["dvmp"] = con(dvmp, "mV/°C", 1)
r["dimp"] = con(dimp, "mA/°C", 2)
r["dp_rel"] = pc(abs((bol.vmp + dvmp / 1e3) * (bol.imp + dimp / 1e3)
                     - bol.pmp) / bol.pmp, 2) + " por °C"
for t in (-20.0, 60.0, 90.0):
    c = P.celula(t)
    k = f"{t:+.0f}".replace("+", "p").replace("-", "m")
    r[f"cel_{k}_p"] = con(c.pmp, "W", 2)
    r[f"cel_{k}_voc"] = con(c.voc, "V", 2)
    r[f"cel_{k}_vmp"] = con(c.vmp, "V", 2)
    r[f"cel_{k}_rel"] = pc(c.pmp / bol.pmp - 1, 0)
r["alfa_cic"] = es(P.ALFA_CIC, 2)
r["mj_ciclos"] = str(P.CICLOS_HOJA)
r["mj_ret"] = pc(P.RETENCION_HOJA, 0)
r["t_carga"] = "entre 0 y 45 °C"
r["t_descarga"] = "entre −20 y 60 °C"

# --- modelo de un diodo a 28 °C ----------------------------------------
d = P.ajustar_diodo(bol)
r["d_a"] = con(d.a * 1e3, "mV", 1)
r["d_rs"] = con(d.rs * 1e3, "mΩ", 0)
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
man, ex = f"{d.i0:.1e}".split("e")
r["d_i0"] = f"{man.replace('.', ',')}·10{str(int(ex)).translate(SUP)} A"
vt = KB_Q * (P.T_HOJA + 273.15)
r["d_vt"] = con(vt * 1e3, "mV", 2)
r["d_n"] = es(d.a / (3 * vt), 2)
vm, im, pm = d.mpp()
r["d_vmp"] = con(vm, "V", 3)
r["d_pmp"] = con(pm, "W", 3)
r["d_voc_half"] = con(d.voc(0.5), "V", 3)
r["d_dvoc_half"] = con((d.voc(1) - d.voc(0.5)) * 1e3, "mV", 0)
r["d_dvoc_teor"] = con(d.a * math.log(2) * 1e3, "mV", 0)
r["d_p_half"] = con(d.mpp(0.5)[2], "W", 3)
r["d_p_half_rel"] = pc(d.mpp(0.5)[2] / pm, 1)

# --- laboratorio -------------------------------------------------------
L = json.loads((REPO / "resultados/10_balance_energia.json").read_text())
r["lab_h"] = con(L["h_km"], "km", 0)
r["lab_torb"] = con(L["t_orb_min"], "min", 1)
r["lab_fecl"] = pc(L["f_eclipse_b0"], 1)
r["lab_tecl"] = con(L["f_eclipse_b0"] * L["t_orb_min"], "min", 1)
r["lab_bat_wh"] = con(L["bateria_wh"], "Wh", 1)
r["lab_bat_kg"] = con(L["bateria_kg"] * 1e3, "g", 0)
r["lab_bat_whkg"] = con(L["bateria_wh"] / L["bateria_kg"], "Wh/kg", 0)
r["lab_pcel_bol28"] = con(L["p_cel_bol_28"], "W", 2)
r["lab_pcel_bol60"] = con(L["p_cel_bol_60"], "W", 2)
r["lab_pcel_fin60"] = con(L["p_cel_fin_60"], "W", 2)
r["lab_gen_ap"] = con(L["gen_apuntado"], "W", 1)
r["lab_gen_giro"] = con(L["gen_giro"], "W", 1)
nombres = ["nominal", "exigente", "nocturno", "giro", "seguro", "beta60"]
for nom, e in zip(nombres, L["escenarios"]):
    r[f"lab_{nom}_socmin"] = pc(e["soc_min"], 0)
    r[f"lab_{nom}_dod"] = pc(e["dod_max"], 0)
    r[f"lab_{nom}_socfin"] = pc(e["soc_fin"], 0)
    r[f"lab_{nom}_carga"] = con(e["p_media_carga"], "W", 2)
    r[f"lab_{nom}_egen"] = con(e["e_gen_wh"], "Wh", 0)
    r[f"lab_{nom}_ecar"] = con(e["e_carga_wh"], "Wh", 0)
for t, m in L["mppt"].items():
    k = f"{float(t):+.0f}".replace("+", "p").replace("-", "m")
    r[f"mppt_{k}_mpp"] = con(m["mpp_w"], "W", 1)
    r[f"mppt_{k}_mppt"] = con(m["mppt_w"], "W", 1)
    r[f"mppt_{k}_vmp"] = con(m["vmp_cadena"], "V", 2)
    for vb, p in m["det_w"].items():
        kv = es(float(vb), 1).replace(",", "_")
        r[f"det_{k}_{kv}"] = con(p, "W", 1)

# --- eclipses y ciclos ---------------------------------------------------
h = 500.0
t_orb = periodo(R_T + h)
r["beta_crit"] = con(beta_critico(h), "°", 1)
r["fecl_60"] = pc(fraccion_eclipse(h, 60.0), 1)
r["tecl_60"] = con(fraccion_eclipse(h, 60.0) * t_orb / 60, "min", 1)
n_anio = P.orbitas_por_anio(h)
r["ciclos_anio"] = es(n_anio, 0)
r["dias_400"] = con(400 / n_anio * 365.25, "días", 0)
r["ciclos_3a"] = es(3 * n_anio, 0)

# --- ejemplo 10.1: potencia necesaria al sol --------------------------
PC, ETA = 4.0, 0.9 * 0.95       # W de carga; conversor por carga/desc.
fe = fraccion_eclipse(h, 0.0)
t_sol, t_ecl = (1 - fe) * t_orb, fe * t_orb
p_sol = (PC * t_sol / 0.9 + PC * t_ecl / ETA) / t_sol
r["ej1_pc"] = con(PC, "W", 1)
r["ej1_tsol"] = con(t_sol / 60, "min", 1)
r["ej1_tecl"] = con(t_ecl / 60, "min", 1)
r["ej1_psol"] = con(p_sol, "W", 2)
r["ej1_ratio"] = es(p_sol / PC, 2)
r["ej1_ncel"] = str(math.ceil(p_sol / (L["p_cel_fin_60"] * 0.9)))
r["ej1_eta"] = es(ETA, 3)

# --- ejemplo 10.2: dimensionar la batería ------------------------------
DOD = 0.20
e_ecl = PC * t_ecl / 3600
e_bat = e_ecl / (DOD * 0.95)
cel_wh = 3.35 * 3.635
r["ej2_eecl"] = con(e_ecl, "Wh", 2)
r["ej2_dod"] = pc(DOD, 0)
r["ej2_ebat"] = con(e_bat, "Wh", 1)
r["ej2_celwh"] = con(cel_wh, "Wh", 2)
r["ej2_ncel"] = str(math.ceil(e_bat / cel_wh))
r["ej2_dod_real"] = pc(e_ecl / 0.95 / L["bateria_wh"], 1)

# --- ejercicios ----------------------------------------------------------
# E3: célula a 80 °C, BOL
c80 = P.celula(80.0)
r["e3_vmp"] = con(c80.vmp, "V", 3)
r["e3_imp"] = con(c80.imp, "A", 3)
r["e3_p"] = con(c80.pmp, "W", 3)
r["e3_rel"] = pc(1 - c80.pmp / bol.pmp, 1)
# E4: 3U a 600 km, β = 0 y β = 50°
for b in (0.0, 50.0):
    kb = f"{b:.0f}"
    r[f"e4_f_{kb}"] = pc(fraccion_eclipse(600.0, b), 1)
    r[f"e4_t_{kb}"] = con(fraccion_eclipse(600.0, b)
                          * periodo(R_T + 600.0) / 60, "min", 1)
r["e4_torb"] = con(periodo(R_T + 600.0) / 60, "min", 1)
r["e4_bcrit"] = con(beta_critico(600.0), "°", 1)
# E7: 3S2P de MJ1
b7 = P.Bateria(s=3, p=2)
r["e7_wh"] = con(b7.energia_wh, "Wh", 1)
r["e7_v"] = (f"{es(3 * 2.5, 1)} a {es(3 * 4.2, 1)} V")
r["e7_m"] = con(b7.masa * 1e3, "g", 0)
r["e7_dod"] = pc(6.0 * fe * t_orb / 3600 / 0.95 / b7.energia_wh, 1)

# E10: modo seguro máximo (laboratorios/10_e10_modo_seguro.py)
S10 = json.loads((REPO / "resultados/10_e10_modo_seguro.json")
                 .read_text())
r["e10_fin"] = con(S10["fin"], "W", 2)
r["e10_principio"] = con(S10["principio"], "W", 2)
r["e10_margen"] = pc(S10["fin"] / S10["p_seguro"] - 1, 0)
r["e10_cauchy"] = con(L["gen_giro"] * 0.9 * (1 - L["f_eclipse_b0"]),
                      "W", 2)

print(json.dumps(r, ensure_ascii=False, indent=1))
