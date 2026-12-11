"""Capítulo 1 — cifras de «Qué es un CubeSat».

Formatos de la CDS Rev. 14.1, física de superficie y volumen (teorema
de Cauchy, potencia solar, eclipse), estadística de pocas misiones y
los resultados del laboratorio (resultados/01_base_datos.json, que
escribe laboratorios/01_base_datos.py). Imprime un JSON {clave: texto}.
Los datos citados de fuentes llevan su fuente en DATOS.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import cubesat as C  # noqa: E402
from misiones.estadistica import wald, wilson  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

# Datos citados (investigacion/fuentes-verificadas.md)
DATOS = {
    # nanosats.eu, «Facts as of 2026 July 31» (consultado 2026-12-10)
    "kulu_fecha": "31 de julio de 2026",
    "kulu_nanosats": 3417, "kulu_cubesats": 3165, "kulu_pq": 109,
    "kulu_paises": 94, "kulu_interplanetarios": 18,
    # Swartwout (2013), JoSS 2(2), 213-233
    "swartwout_fallo_global": "más del 40 %",
    # SpaceX Transporter 2026 según fuentes secundarias
    "spacex_usd_kg": 7000, "spacex_min_kg": 50,
}


caida_eclipse = C.caida_eclipse
potencia_volteo = C.potencia_volteo


r = {}
for k, v in DATOS.items():
    r[k] = es(v, 0) if isinstance(v, int) else v
r["spacex_min_usd"] = es(DATOS["spacex_usd_kg"]
                         * DATOS["spacex_min_kg"], 0) + " USD"

# --- formatos ------------------------------------------------------
for f in list(C.FORMATOS.values()) + [C.POCKETQUBE_1P]:
    k = f.nombre.replace(".", "_")
    r[f"{k}_dim"] = (f"{es(f.x_mm, 1)} × {es(f.y_mm, 1)} × "
                     f"{es(f.z_mm, 1)} mm")
    r[f"{k}_vol"] = con(f.volumen_l, "L", 3 if f.volumen_l < 1 else 2)
    r[f"{k}_masa"] = con(f.masa_max_kg, "kg",
                         3 if f.masa_max_kg < 1 else 2)
    r[f"{k}_rho"] = con(f.densidad_max, "kg/L", 2)
    r[f"{k}_sup"] = con(f.superficie_m2 * 1e4, "cm²", 0)
    am = f.superficie_m2 / 4 / f.masa_max_kg
    r[f"{k}_amedia"] = con(f.superficie_m2 / 4 * 1e4, "cm²", 1)
    r[f"{k}_am"] = con(am * 1e4, "cm²/kg", 1)
    r[f"{k}_am_num"] = am
r["masa_1u_rev13"] = con(C.MASA_1U_REV13, "kg", 2)
r["sube_1u"] = pc(C.FORMATOS["1U"].masa_max_kg / C.MASA_1U_REV13 - 1, 0)

# A/m del 1P frente al 1U y al 12U
am = {k: v for k, v in r.items() if k.endswith("_am_num")}
r["am_1p_1u"] = es(am["1P_am_num"] / am["1U_am_num"], 2)
r["am_1u_12u"] = es(am["1U_am_num"] / am["12U_am_num"], 2)
for k in list(am):
    del r[k]

# --- la célula de la hoja de datos -----------------------------------
p_vi = C.CELULA_VMP * C.CELULA_IMP
p_eta = C.potencia_celula(C.S_HOJA)
p_cel = C.potencia_celula()            # a 1360,8 W/m²
r["s_sol"] = con(C.S_SOL, "W/m²", 1)
r["cel_area"] = con(C.CELULA_AREA_M2 * 1e4, "cm²", 2)
r["cel_eta"] = pc(C.CELULA_ETA, 1)
r["cel_vmp"] = con(C.CELULA_VMP * 1e3, "mV", 0)
r["cel_imp"] = con(C.CELULA_IMP * 1e3, "mA", 0)
r["cel_p_vi"] = con(p_vi, "W", 3)
r["cel_p_eta"] = con(p_eta, "W", 3)
r["cel_p"] = con(p_cel, "W", 2)
r["cel_p60"] = con(C.potencia_celula(theta_deg=60), "W", 2)
r["cel_dif"] = pc(abs(p_vi - p_eta) / p_eta, 1)

# --- potencia por formato -----------------------------------------
h = 500.0
fe = caida_eclipse(h)
r["h_ej"] = con(h, "km", 0)
r["f_eclipse"] = pc(fe, 1)
r["f_eclipse_400"] = pc(caida_eclipse(400), 1)
r["f_eclipse_800"] = pc(caida_eclipse(800), 1)
for f in C.FORMATOS.values():
    k = f.nombre.replace(".", "_")
    n, p_luz = potencia_volteo(f, p_cel)
    r[f"{k}_ncel"] = str(n)
    r[f"{k}_pluz"] = con(p_luz, "W", 1)
    r[f"{k}_porb"] = con(p_luz * (1 - fe), "W", 1)
    r[f"{k}_wkg"] = con(p_luz * (1 - fe) / f.masa_max_kg, "W/kg", 2)
    # cara mayor apuntada al Sol: lo máximo sin paneles desplegables
    a = sorted([f.x_mm, f.y_mm, f.z_mm])
    r[f"{k}_pcara"] = con(C.celulas_en_cara(a[1], a[2]) * p_cel,
                          "W", 1)

# --- estadística de pocas misiones -------------------------------
lo, hi = wilson(2, 3)
wl, wh = wald(2, 3)
r["w23"] = f"de {pc(lo, 0)} a {pc(hi, 0)}"
r["wald23"] = f"de {pc(wl, 0)} a {pc(wh, 0)}"
lo, hi = wilson(0, 2)
r["w02"] = f"de {pc(lo, 0)} a {pc(hi, 0)}"
lo, hi = wilson(30, 50)
r["w3050"] = f"de {pc(lo, 0)} a {pc(hi, 0)}"
rs = 0.95 ** 10
r["serie_10_95"] = es(rs, 2)
r["serie_10_99"] = es(0.99 ** 10, 2)
r["serie_obj_09"] = es(0.9 ** (1 / 10), 4)

lo, hi = wilson(2, 5)
r["w25"] = f"de {pc(lo, 0)} a {pc(hi, 0)}"
wl, wh = wald(2, 5)
r["wald25"] = f"de {pc(wl, 0)} a {pc(wh, 0)}"
r["serie_12_97"] = es(0.97 ** 12, 2)
r["serie_12_obj"] = es(0.9 ** (1 / 12), 4)

# --- ejercicio 5: 3U de 3 kg ------------------------------------
r["e5_am3kg"] = con(C.FORMATOS["3U"].superficie_m2 / 4 / 3.0 * 1e4,
                    "cm²/kg", 1)
r["e5_sup_m2"] = con(C.FORMATOS["3U"].superficie_m2, "m²", 4)

# --- ejemplo 1.1: 2,5 L de equipos a 2 kg/L en un 3U --------------
v_eq, rho_eq = 2.5, 2.0
r["ej1_veq"] = con(v_eq, "L", 1)
r["ej1_rhoeq"] = con(rho_eq, "kg/L", 0)
r["ej1_meq"] = con(v_eq * rho_eq, "kg", 1)
r["ej1_frac"] = pc(v_eq / C.FORMATOS["3U"].volumen_l, 0)
r["ej1_resto"] = con(C.FORMATOS["3U"].masa_max_kg - v_eq * rho_eq,
                     "kg", 1)

# --- ejercicio 10: elegir formato ---------------------------------
VOL_REQ, MASA_REQ, P_REQ = 1.6 + 1.5, 2.6 + 1.8, 5.0
r["e10_vol"] = con(VOL_REQ, "L", 1)
r["e10_masa"] = con(MASA_REQ, "kg", 1)
f3 = C.FORMATOS["3U"]
_, p3 = potencia_volteo(f3, p_cel)
p3o = p3 * (1 - fe)
r["e10_p3u"] = con(p3o, "W", 1)
r["e10_margen_p"] = pc(p3o / P_REQ - 1, 0)
r["e10_margen_m"] = pc(f3.masa_max_kg / MASA_REQ - 1, 0)
r["e10_margen_v"] = pc(f3.volumen_l / VOL_REQ - 1, 0)
a = sorted([f3.x_mm, f3.y_mm, f3.z_mm])
p_apunt = C.celulas_en_cara(a[1], a[2]) * p_cel * (1 - fe)
r["e10_p3u_apunt"] = con(p_apunt, "W", 1)
r["3U_porb800"] = con(p3 * (1 - caida_eclipse(800)), "W", 1)

# --- lanzamiento: cuentas con la tarifa de fuente secundaria ---------
tar, mmin = DATOS["spacex_usd_kg"], DATOS["spacex_min_kg"]
r["lanz_3u_tarifa"] = es(tar * 6, 0) + " USD"
r["lanz_3u_solo"] = es(tar * mmin / 6, 0) + " USD/kg"
r["lanz_n3u"] = str(int(mmin // 6))

# --- laboratorio (datos SINTÉTICOS del repositorio) ------------------
L = json.loads((REPO / "resultados/01_base_datos.json").read_text())
g = L["global"]
r["lab_n"] = es(L["n_total"], 0)
r["lab_lanz"] = es(L["n_lanzamiento_fallido"], 0)
r["lab_orbita"] = es(g["n"], 0)
r["lab_p"] = pc(g["p"], 1)
r["lab_ic"] = f"{pc(g['ic95'][0], 1)} a {pc(g['ic95'][1], 1)}"
for o, t in L["por_organizacion"].items():
    r[f"lab_{o}_n"] = es(t["n"], 0)
    r[f"lab_{o}_p"] = pc(t["p"], 1)
    r[f"lab_{o}_ic"] = (f"{pc(t['ic95'][0], 0)} a "
                        f"{pc(t['ic95'][1], 0)}")
par = L["pareto_subsistemas"]
r["lab_fallos"] = es(sum(n for _, n in par), 0)
r["lab_pareto1"] = f"{par[0][0]} ({par[0][1]})"
desc = dict(par).get("desconocido", 0)
r["lab_desc"] = pc(desc / sum(n for _, n in par), 0)
a0 = min(L["por_anio"], key=int)
r["lab_anio0"] = a0
r["lab_anio0_n"] = es(L["por_anio"][a0]["n"], 0)
lo0, hi0 = L["por_anio"][a0]["ic95"]
r["lab_anio0_ic"] = f"{pc(lo0, 0)} a {pc(hi0, 0)}"

E11 = json.loads((REPO / "resultados/01_e11_por_formato.json")
                 .read_text())
for fm, t in E11.items():
    k = fm.replace(".", "_")
    r[f"e11_{k}_n"] = es(t["n"], 0)
    r[f"e11_{k}_p"] = pc(t["p"], 0)
    r[f"e11_{k}_ic"] = f"{pc(t['ic95'][0], 0)} a {pc(t['ic95'][1], 0)}"

print(json.dumps(r, ensure_ascii=False, indent=1))
