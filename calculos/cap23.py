"""Capítulo 23 — cifras de «Proyecto integrador».

Los presupuestos de la misión de ejemplo EJ-1 (datos INVENTADOS), que
calcula laboratorios/23_presupuestos.py en resultados/23_presupuestos.json,
y la política de márgenes de la ESA para CubeSats IOD (2016). Imprime un
JSON {clave: texto}. Los datos citados llevan su fuente en DATOS.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import atmosfera as AT  # noqa: E402
from misiones import cubesat as C  # noqa: E402
from misiones import presupuestos as PR  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

DATOS = {
    # ESA TEC-SY/77/2016/POL/RW, Issue 1 Rev 0, 18 feb 2016, § 2.2–2.4
    "esa_ref": "TEC-SY/77/2016/POL/RW",
    "esa_sistema": 0.20, "esa_existente": 0.05, "esa_menores": 0.10,
    "esa_nuevo": 0.20, "esa_ram": 0.50, "esa_cpu": 0.50,
    # IADC-02-01 Rev. 4 (2025): 25 años; FCC y ESA: 5 años
    "iadc_anios": 25, "fcc_anios": 5,
}

r = {}
r["esa_ref"] = DATOS["esa_ref"]
for k in ("esa_sistema", "esa_existente", "esa_menores", "esa_nuevo",
          "esa_ram", "esa_cpu"):
    r[k] = pc(DATOS[k], 0)
r["iadc_anios"] = con(DATOS["iadc_anios"], "años", 0)
r["fcc_anios"] = con(DATOS["fcc_anios"], "años", 0)

M = json.loads((REPO / "datos/23_mision_ejemplo.json").read_text())
L = json.loads((REPO / "resultados/23_presupuestos.json").read_text())
g = L["geometria"]
r["h"] = con(M["orbita"]["h_km"], "km", 0)
r["ltan"] = "10:30"
r["i"] = es(g["i_deg"], 2) + "°"
r["beta_min"] = es(g["beta_min"], 1) + "°"
r["beta_max"] = es(g["beta_max"], 1) + "°"
r["f_ecl"] = pc(g["f_eclipse"], 1)
r["f_ecl_b0"] = pc(g["f_eclipse_b0"], 1)
r["periodo"] = con(g["periodo_s"] / 60, "min", 1)

# --- masa ----------------------------------------------------------
ma = L["masa"]
r["m_nom"] = con(ma["nominal"], "kg", 2)
r["m_mad"] = con(ma["madurez"], "kg", 2)
r["m_lim"] = con(ma["limite"], "kg", 2)
r["m_margen"] = pc(ma["margen"], 0)
r["m_ver"] = ma["veredicto"]
r["m_sis"] = con(ma["madurez"] * 1.2, "kg", 2)
r["m_mad_pc"] = pc(ma["madurez"] / ma["nominal"] - 1, 1)
for i, (nom, v, mad) in enumerate(M["masa"], 1):
    r[f"mi_{i}"] = con(v, "kg", 2)
    r[f"mi_{i}_mad"] = pc(PR.MADUREZ[mad], 0)
    r[f"mi_{i}_tot"] = con(v * (1 + PR.MADUREZ[mad]), "kg", 3)

# --- potencia y energía ---------------------------------------------
po = L["potencia"]
r["p_nom"] = con(po["consumo_nominal"], "W", 2)
r["p_mad"] = con(po["consumo_madurez"], "W", 2)
r["p_sol"] = con(po["p_sol"], "W", 2)
r["p_gen"] = con(po["generacion"], "W", 2)
r["p_margen"] = pc(po["margen"], 0)
r["p_ver"] = po["veredicto"]
r["n_cel"] = str(po["n_celulas"])
r["n_cara"] = str(po["n_celulas"] // 4)
r["beta_luz"] = es(po["beta_luz"], 1) + "°"
r["tx_ciclo"] = pc(po["tx_ciclo"], 2)
r["cel_p"] = con(C.potencia_celula(), "W", 2)
r["cuatro_pi"] = es(4 / math.pi, 3)
r["cos_beta"] = es(math.cos(math.radians(po["beta_luz"])), 3)
pa = M["paneles"]
r["deg"] = es(pa["degradacion_fin_vida"], 2)
r["mppt"] = es(pa["rend_mppt"], 2)
ba = L["bateria"]
r["t_ecl"] = con(ba["t_eclipse_s"] / 60, "min", 1)
r["dod"] = pc(ba["dod"], 1)
r["dod_max"] = pc(ba["dod_max"], 0)
r["cap_bat"] = con(M["bateria"]["capacidad_wh"], "Wh", 0)
r["e_ecl"] = con(po["consumo_madurez"] * ba["t_eclipse_s"] / 3600,
                 "Wh", 2)
for i, (nom, w, c, mad) in enumerate(M["cargas"], 1):
    ciclo = po["tx_ciclo"] if c == "pasos" else c
    r[f"ci_{i}_w"] = con(w, "W", 2)
    r[f"ci_{i}_c"] = pc(ciclo, 1 if ciclo < 0.1 else 0)
    r[f"ci_{i}_med"] = con(w * ciclo, "W", 3)

# --- datos, enlace, memoria y vida -------------------------------------
da = L["datos"]
r["d_gen"] = con(da["generado"] / 1e3, "kB/día", 0)
r["d_cap"] = con(da["capacidad"] / 1e3, "kB/día", 0)
r["d_margen"] = pc(da["margen"], 0)
r["d_ver"] = da["veredicto"]
r["d_req"] = pc(da["requerido"], 0)
r["d_img"] = str(M["datos"]["img_dia"])
r["d_img_kb"] = con(M["datos"]["img_b"] / 1e3, "kB", 0)
r["d_min_dia"] = con(da["min_dia"], "min", 1)
img_max = ((da["capacidad"] / (1 + da["requerido"]))
           - M["datos"]["hk_b_dia"]) / M["datos"]["img_b"]
r["d_img_max"] = es(img_max, 2)
r["d_img_ok"] = str(int(img_max))
en = L["enlace"]
r["l_d"] = con(en["d_km"], "km", 0)
r["l_pire"] = con(en["pire_dbw"], "dBW", 1)
r["l_lfs"] = con(en["lfs_db"], "dB", 1)
r["l_c"] = con(en["c_dbw"], "dBW", 1)
r["l_n0"] = con(en["n0_dbw_hz"], "dBW/Hz", 1)
r["l_ebn0"] = con(en["eb_n0_db"], "dB", 1)
r["l_margen"] = con(en["margen_db"], "dB", 1)
r["l_req"] = con(en["requerido"], "dB", 0)
r["l_ver"] = en["veredicto"]
r["l_tasa_db"] = con(10 * math.log10(M["enlace"]["tasa_bps"]), "dB·Hz",
                     1)
r["l_f"] = con(M["enlace"]["f_hz"] / 1e6, "MHz", 0)
r["l_lam"] = con(PR.C_LUZ / M["enlace"]["f_hz"], "m", 3)
r["l_tasa_max"] = con(M["enlace"]["tasa_bps"]
                      * 10 ** ((en["margen_db"] - en["requerido"]) / 10),
                      "bit/s", 0)
me = L["memoria"]
r["ram_margen"] = pc(me["margen"], 0)
r["ram_ver"] = me["veredicto"]
r["cpu"] = pc(me["cpu_pico"], 0)
vi = L["vida"]
r["v_area"] = con(vi["area_media"] * 1e4, "cm²", 0)
r["v_b"] = con(vi["b"], "kg/m²", 1)
for k, v in vi["anios"].items():
    r[f"v_{k}"] = con(v, "años", 1)
r["v_cumple_5"] = ", ".join(k for k, v in vi["anios"].items() if v <= 5)

# --- sensibilidades -------------------------------------------------
# potencia con la degradación del 0,85 al 0,75 y con β = 0 (otra órbita)
p_075 = po["p_sol"] / pa["degradacion_fin_vida"] * 0.75
r["s_p075"] = pc(PR.margen_disponible(p_075 * (1 - g["f_eclipse"]),
                                      po["consumo_madurez"]), 0)
p_b0 = po["p_sol"] / math.cos(math.radians(po["beta_luz"]))
r["s_pb0"] = pc(PR.margen_disponible(p_b0 * (1 - g["f_eclipse_b0"]),
                                     po["consumo_madurez"]), 0)
# la cámara pasa de «nuevo» a ser el doble de lo previsto
cam = [c for c in M["cargas"] if c[0] == "Cámara"][0]
extra = cam[1] * cam[2] * (1 + PR.MADUREZ[cam[3]])
r["s_pcam"] = pc(PR.margen_disponible(po["generacion"],
                                      po["consumo_madurez"] + extra), 0)

# degradación con la que el margen de potencia baja al 20 %
gen_sin_deg = (po["p_sol"] / pa["degradacion_fin_vida"]
               * (1 - g["f_eclipse"]))
deg20 = 1.2 * po["consumo_madurez"] / gen_sin_deg
r["s_deg20"] = es(deg20, 2)
gen30 = M["datos"]["hk_b_dia"] + 0.7 * M["datos"]["img_b"] * 3
r["s_comp30"] = pc(PR.margen_disponible(da["capacidad"], gen30), 0)

# --- ejercicios -----------------------------------------------------------
nom, mad = PR.con_madurez([("a", 1.2, "existente"),
                           ("b", 0.8, "cambios menores"),
                           ("c", 1.5, "nuevo")])
r["e2_nom"] = con(nom, "kg", 2)
r["e2_mad"] = con(mad, "kg", 2)
r["e2_sis"] = con(mad * 1.2, "kg", 2)
r["e2_marg2u"] = pc(PR.margen_disponible(4.0, mad), 0)
e3 = PR.enlace(2.0, 0.0, 12.0, 1695.0, 437e6, 500.0, 19200, 6.0, 10.0)
r["e3_ebn0"] = con(e3["eb_n0_db"], "dB", 1)
r["e3_margen"] = con(e3["margen_db"], "dB", 1)
r["e4_dod"] = pc(PR.profundidad_descarga(5.0, 35.4 * 60, 20.0), 1)
r["e4_dod2"] = pc(PR.profundidad_descarga(5.0, 35.4 * 60, 30.0), 1)

# ejercicio 7: vela de frenado para 5 años con actividad baja
lo, hi = 0.0, 2.0
for _ in range(30):
    mid = (lo + hi) / 2
    bb = AT.coef_balistico(ma["madurez"], vi["area_media"] + mid / 2,
                           M["vida"]["cd"])
    if AT.vida_orbital(M["orbita"]["h_km"], bb, "bajo",
                       dt_dias=5.0) > 5.0:
        lo = mid
    else:
        hi = mid
r["e7_vela"] = con(hi, "m²", 2)
r["e7_b"] = con(AT.coef_balistico(ma["madurez"], vi["area_media"]
                                  + hi / 2, M["vida"]["cd"]),
                "kg/m²", 1)

print(json.dumps(r, ensure_ascii=False, indent=1))
