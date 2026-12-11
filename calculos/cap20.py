"""Capítulo 20 — cifras de «Integración y pruebas (AIT)».

Perfiles de vibración de GEVS, ecuación de Miles, el laboratorio de
vibración (resultados/20_vibracion.json, que escribe
laboratorios/20_vibracion.py), el ensayo de vacío térmico de un nodo,
las pruebas sin fallos y las salas limpias. Imprime un JSON
{clave: texto}. Los datos citados llevan su fuente en DATOS.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import ait as A  # noqa: E402
from misiones import cubesat as C  # noqa: E402
from misiones import orbita as O  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

DATOS = {
    # NASA GSFC-STD-7000B (GEVS), 28 abr 2021, tabla 2.2-2
    "gevs_rev": "GSFC-STD-7000B",
    "gevs_fecha": "28 de abril de 2021",
    "dur_calif_min": 2, "dur_pf_min": 1, "dur_acept_min": 1,
    "tvac_margen_c": 10, "tvac_margen_acept_c": 5,
    # GEVS, tabla 2.6-1 y § 2.6.3.2.2.1
    "tvac_ciclos_total": 12, "tvac_ciclos_sistema": 4,
    "tvac_rampa_max": 1.0, "tvac_tol_c": 2,
    # GEVS, § 2.3.4 y apéndice B (2018)
    "horas_operacion": 1000, "horas_sin_fallo": 350,
    "horas_cal": 100, "horas_frio": 100, "horas_rodaje_cubesat": 500,
    # CDS Rev. 14.1, § 2.1.7, 2.4.4 y 2.4.5
    "tml_max": 1.0, "cvcm_max": 0.1, "despliegue_min": 30,
    "rf_min": 45,
    # GEVS, apéndice B: modos por debajo de 100 Hz piden modelo
    "f_min_modelo_hz": 100,
}

r = {k: (str(v) if isinstance(v, int) else v) for k, v in DATOS.items()}
r["tml_max"] = pc(DATOS["tml_max"] / 100, 1)
r["cvcm_max"] = pc(DATOS["cvcm_max"] / 100, 1)
r["tvac_rampa_max"] = con(DATOS["tvac_rampa_max"], "°C/min", 1)
r["horas_operacion_dias"] = con(DATOS["horas_operacion"] / 24, "días", 1)
r["horas_rodaje_dias"] = con(DATOS["horas_rodaje_cubesat"] / 24,
                             "días", 1)

# --- perfiles de GEVS ---------------------------------------------
for nombre, p in (("calif", A.GEVS_CALIF), ("acept", A.GEVS_ACEPT),
                  ("mo", A.GEVS_MANO_OBRA)):
    r[f"grms_{nombre}"] = con(A.grms(p), "grms", 2)
r["pend_1"] = con(A.pendiente_db_oct(20, 0.026, 50, 0.16), "dB/oct", 2)
r["oct_1"] = es(math.log2(50 / 20), 2)
# ejemplo 20.1: el área de cada tramo
c = A.GEVS_CALIF
areas = []
for (f1, a1), (f2, a2) in zip(c, c[1:]):
    areas.append(A.grms([(f1, a1), (f2, a2)]) ** 2)
for i, ar in enumerate(areas, 1):
    r[f"area_{i}"] = con(ar, "g²", 1)
r["area_total"] = con(sum(areas), "g²", 1)
r["area_frac_meseta"] = pc(areas[1] / sum(areas), 0)
toda = math.sqrt(0.16 * (2000 - 20))
r["meseta_toda"] = con(toda, "grms", 1)
r["meseta_exceso"] = pc(toda / A.grms(A.GEVS_CALIF) - 1, 0)
r["b_1"] = es(math.log(0.16 / 0.026) / math.log(50 / 20), 3)
r["mas3db"] = es(10 ** 0.3, 3)
r["mas3db_grms"] = es(10 ** 0.15, 3)
r["cal_sobre_acept"] = es(A.grms(A.GEVS_CALIF) / A.grms(A.GEVS_ACEPT), 3)

# --- Miles: tarjeta de 180 Hz y Q = 20 -------------------------------
FN, Q = 180.0, 20.0
gm = A.miles(FN, Q, 0.16)
r["fn"] = con(FN, "Hz", 0)
r["q"] = es(Q, 0)
r["zeta"] = pc(1 / (2 * Q), 1)
r["miles"] = con(gm, "grms", 1)
r["miles_3s"] = con(3 * gm, "g", 0)
d = A.desplazamiento_rms(gm, FN)
r["desp_rms"] = con(d * 1e3, "mm", 3)
r["desp_3s"] = con(3 * d * 1e3, "mm", 2)
r["ancho_banda"] = con(math.pi / 2 * FN / Q, "Hz", 1)
r["amplif"] = es(gm / A.grms(A.GEVS_CALIF), 2)
gm300 = A.miles(300.0, Q, 0.16)
r["miles_300"] = con(gm300, "grms", 1)
r["desp_300"] = con(3 * A.desplazamiento_rms(gm300, 300.0) * 1e3,
                    "mm", 2)
gm1200 = A.miles(1200.0, Q, float(A.asd(A.GEVS_CALIF, 1200.0)))
r["asd_1200"] = con(float(A.asd(A.GEVS_CALIF, 1200.0)), "g²/Hz", 3)
r["miles_1200"] = con(gm1200, "grms", 1)

# --- laboratorio (modelo SUPUESTO) -----------------------------------
L = json.loads((REPO / "resultados/20_vibracion.json").read_text())
for k in ("sano", "tornillo"):
    e = L[k]
    r[f"lab_{k}_entrada"] = con(e["grms_entrada"], "grms", 2)
    r[f"lab_{k}_resp"] = con(e["grms_respuesta"], "grms", 1)
    r[f"lab_{k}_miles"] = con(e["miles_g"], "grms", 1)
    r[f"lab_{k}_pico"] = con(e["pico_respuesta_g"], "g", 0)
    r[f"lab_{k}_antes"] = con(e["firma_antes_hz"], "Hz", 0)
    r[f"lab_{k}_despues"] = con(e["firma_despues_hz"], "Hz", 0)
    r[f"lab_{k}_cambio"] = pc(e["cambio"], 1)
    r[f"lab_{k}_desp"] = con(e["desp_rms_mm"], "mm", 3)
r["lab_rigidez"] = pc(L["rigidez_defecto"], 0)
r["lab_umbral"] = pc(L["umbral"], 0)
r["lab_teorico"] = pc(math.sqrt(L["rigidez_defecto"]) - 1, 1)
r["lab_pico_sigma"] = es(L["sano"]["pico_respuesta_g"]
                         / L["sano"]["grms_respuesta"], 1)
r["lab_resolucion"] = con(8192.0 / 8192, "Hz", 0)

# --- vacío térmico: un 3U de 4 kg como un nodo ----------------------
M3U, C_ESP, EPS = 4.0, 900.0, 0.85
area = C.FORMATOS["3U"].superficie_m2
tau = A.tau_radiativa(M3U, C_ESP, EPS, area, 293.15)
r["tv_masa"] = con(M3U, "kg", 1)
r["tv_c"] = con(C_ESP, "J/(kg·K)", 0)
r["tv_eps"] = es(EPS, 2)
r["tv_area"] = con(area, "m²", 3)
r["tv_tau_h"] = con(tau / 3600, "h", 2)
r["tv_tau_frio_h"] = con(A.tau_radiativa(M3U, C_ESP, EPS, area, 253.15)
                         / 3600, "h", 2)
r["tv_2c_h"] = con(A.tiempo_hasta(70.0, 2.0, tau) / 3600, "h", 1)
r["tv_ln"] = es(math.log(70 / 2), 2)
AFT = (-10.0, 40.0)                 # rango admisible SUPUESTO
TC, TF = AFT[1] + 10, AFT[0] - 10
r["tv_aft"] = f"de {es(AFT[0], 0)} a {es(AFT[1], 0)} °C"
r["tv_cal"] = con(TC, "°C", 0)
r["tv_frio"] = con(TF, "°C", 0)
ts = np.arange(0, 60 * 3600, 10.0)
ent, fin = A.perfil_tvac(ts, TC, TF, 4.0, 1.0, 4)
sat = A.simular_tvac(ts, ent, M3U, C_ESP, EPS, area)
r["tv_duracion_h"] = con(fin / 3600, "h", 1)
r["tv_sat_max"] = con(float(sat.max()), "°C", 1)
r["tv_sat_min"] = con(float(sat.min()), "°C", 1)
# tiempo en la 1.ª meseta caliente hasta quedar a 2 °C de la camisa
t_llega = (TC - 20.0) / (1.0 / 60)
m = (ts >= t_llega) & (np.abs(sat - TC) <= 2.0)
r["tv_estab_h"] = con((ts[m][0] - t_llega) / 3600, "h", 1)
# la meseta fría: ¿cuánto tarda en quedar a 2 °C de la camisa?
t_frio = t_llega + 4.0 * 3600 + (TC - TF) / (1.0 / 60)
mf = (ts >= t_frio) & (ts <= t_frio + 4.0 * 3600)
r["tv_frio_fin_meseta"] = con(float(sat[mf][-1]), "°C", 1)
ts2 = np.arange(0, 120 * 3600, 10.0)
ent2, _ = A.perfil_tvac(ts2, TC, TF, 12.0, 1.0, 1)
sat2 = A.simular_tvac(ts2, ent2, M3U, C_ESP, EPS, area)
t_f2 = t_llega + 12.0 * 3600 + (TC - TF) / (1.0 / 60)
m2 = (ts2 >= t_f2) & (np.abs(sat2 - TF) <= 2.0)
r["tv_estab_frio_h"] = con((ts2[m2][0] - t_f2) / 3600, "h", 1)

# --- pruebas sin fallos -------------------------------------------
r["sr_n_95_90"] = str(A.pruebas_necesarias(0.95, 0.90))
r["sr_n_90_90"] = str(A.pruebas_necesarias(0.90, 0.90))
r["sr_n_99_90"] = str(A.pruebas_necesarias(0.99, 0.90))
r["sr_r_10_90"] = es(A.fiabilidad_demostrada(10, 0.90), 3)
r["sr_r_10_50"] = es(A.fiabilidad_demostrada(10, 0.50), 3)
r["sr_r_5_90"] = es(A.fiabilidad_demostrada(5, 0.90), 3)
r["sr_r_3_90"] = es(A.fiabilidad_demostrada(3, 0.90), 3)
r["sr_r_20_90"] = es(A.fiabilidad_demostrada(20, 0.90), 3)

# --- salas limpias ISO 14644-1 ------------------------------------
for cl in (5, 7, 8):
    r[f"iso{cl}_05"] = es(A.iso14644(cl, 0.5), 0)
r["iso8_5um"] = es(A.iso14644(8, 5.0), 0)
r["iso_cociente"] = es((5.0 / 0.5) ** 2.08, 0)

# --- un día en la vida a 500 km ------------------------------------
p500 = O.periodo(O.R_T + 500.0)
r["dia_periodo"] = con(p500 / 60, "min", 1)
r["dia_orbitas"] = es(86400 / p500, 1)
r["dia_eclipses"] = str(int(86400 // p500))
r["dia_eclipse_min"] = con(C.caida_eclipse(500.0) * p500 / 60, "min", 1)

# --- desgasificación: ejemplo -------------------------------------
r["des_masa"] = con(150.0, "g", 0)
r["des_tml"] = con(150.0 * DATOS["tml_max"] / 100, "g", 1)
r["des_cvcm"] = con(150.0 * DATOS["cvcm_max"] / 100 * 1e3, "mg", 0)

# --- ejercicios -------------------------------------------------
r["e1_6db_asd"] = es(10 ** 0.6, 2)
r["e1_6db_grms"] = es(10 ** 0.3, 2)
r["e2_oct"] = es(math.log2(80 / 20), 0)
r["e2_pend"] = con(A.pendiente_db_oct(20, 0.01, 80, 0.04), "dB/oct", 2)
r["e2_b"] = es(math.log(4) / math.log(4), 0)
r["iso7_5um"] = es(A.iso14644(7, 5.0), 0)
g5 = A.miles(400.0, 15.0, 0.16)
r["e5_g"] = con(g5, "grms", 1)
r["e5_d3"] = con(3 * A.desplazamiento_rms(g5, 400.0) * 1e3, "mm", 2)
a900 = float(A.asd(A.GEVS_CALIF, 900.0))
g9 = A.miles(900.0, 15.0, a900)
r["e5_asd900"] = con(a900, "g²/Hz", 3)
r["e5_g900"] = con(g9, "grms", 1)
r["e5_d900"] = con(3 * A.desplazamiento_rms(g9, 900.0) * 1e3, "mm", 2)
t20 = A.tau_radiativa(2.5, 900.0, 0.85, 0.10, 293.15)
tm20 = A.tau_radiativa(2.5, 900.0, 0.85, 0.10, 253.15)
r["e6_tau20"] = con(t20 / 3600, "h", 2)
r["e6_taum20"] = con(tm20 / 3600, "h", 2)
r["e6_ln"] = es(math.log(30), 2)
r["e6_t20"] = con(A.tiempo_hasta(60, 2, t20) / 3600, "h", 1)
r["e6_tm20"] = con(A.tiempo_hasta(60, 2, tm20) / 3600, "h", 1)
r["e7_r90"] = es(A.fiabilidad_demostrada(8, 0.90), 3)
r["e7_r50"] = es(A.fiabilidad_demostrada(8, 0.50), 3)
for nom, (lo, hi), mg in (("pf", (-5, 35), 10), ("ac", (-5, 35), 5)):
    r[f"e9_{nom}"] = f"{es(lo - mg, 0)} °C y {es(hi + mg, 0)} °C"

print(json.dumps(r, ensure_ascii=False, indent=1))
