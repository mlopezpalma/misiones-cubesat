"""Capítulo 8 — cifras de «El lanzamiento».

Requisitos de la CDS Rev. 14.1, perfiles de vibración aleatoria y
factores de GEVS (GSFC-STD-7000B), ecuación de Miles, choque,
separación del dispensador (Clohessy-Wiltshire) y los resultados del
laboratorio (resultados/08_vibracion.json y 08_e11_q.json).
Imprime un JSON {clave: texto}. Los datos citados van en DATOS; los
valores de ejemplo marcados HIPÓTESIS no son de ningún lanzador.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from misiones import lanzamiento as L  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402
from misiones.orbita import MU, R_T, periodo  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

DATOS = {
    # CDS Rev. 14.1 (2022): 2.3.2, 2.3.3, 2.3.5.2, 2.3.7, 2.3.8, 2.4.3.1,
    # 2.4.4 y 2.4.5
    "cds_espera_despliegue_min": 30, "cds_espera_rf_min": 45,
    "cds_inhib_rf": 3, "cds_inhib_despl": 3, "cds_rbf_mm": 6.5,
    "cds_rtc_khz": 320, "cds_rtc_ma": 10, "cds_reentrada_j": 15,
    # GSFC-STD-7000B, tablas 2.4-3 y 2.4-4 (valores impresos)
    "gevs_calif_grms": 14.1, "gevs_acept_grms": 10.0,
    "gevs_mano_obra_grms": 6.8, "gevs_masa_kg": 22.7,
    # Transporter-16 (marzo de 2026) y -17 (7 de julio de 2026), según
    # Exolaunch y la prensa especializada [S]
    "t16_cargas": 119, "t16_exo": 57, "t16_exo_cubesats": 31,
    "t17_sats": 81, "t17_exo": 49, "t17_exo_cubesats": 30,
}

r = {}
for k, v in DATOS.items():
    r[k] = es(v, 1) if isinstance(v, float) else str(v)
r["cds_espera_despliegue"] = f"{DATOS['cds_espera_despliegue_min']} min"
r["cds_espera_rf"] = f"{DATOS['cds_espera_rf_min']} min"
r["cds_rbf"] = con(DATOS["cds_rbf_mm"], "mm", 1)
r["cds_rtc"] = f"{DATOS['cds_rtc_khz']} kHz"
r["cds_rtc_i"] = f"{DATOS['cds_rtc_ma']} mA"
r["cds_15j"] = f"{DATOS['cds_reentrada_j']} J"

# --- perfiles de GEVS --------------------------------------------------
for nombre, p in (("calif", L.GEVS_CALIF), ("acept", L.GEVS_ACEPT),
                  ("mano", L.GEVS_MANO_OBRA)):
    r[f"grms_{nombre}"] = con(L.grms(p), "grms", 2)
    r[f"meseta_{nombre}"] = con(max(a for _, a in p), "g²/Hz", 2)
    r[f"extremo_{nombre}"] = con(p[0][1], "g²/Hz", 3)
    s = L.pendiente_db_oct(*p[0], *p[1])
    r[f"pend_{nombre}"] = con(s, "dB/oct", 2)
r["dif_db"] = con(10 * math.log10(L.grms(L.GEVS_CALIF) ** 2
                                  / L.grms(L.GEVS_ACEPT) ** 2), "dB", 1)
r["razon_grms"] = es(L.grms(L.GEVS_CALIF) / L.grms(L.GEVS_ACEPT), 3)
for k, v in L.FS_ALEATORIO.items():
    r[f"fs_al_{k}"] = es(v, 2)
for k, v in L.FS_ESTATICO.items():
    r[f"fs_es_{k}"] = es(v, 2)

# rectángulo «ingenuo» 20–2000 Hz a la ASD de la meseta
r["rect_grms"] = con(math.sqrt(0.16 * (2000 - 20)), "g", 1)

# --- probabilidad gaussiana de superar kσ -------------------------------
for k in (1, 2, 3):
    r[f"p_{k}s"] = pc(math.erfc(k / math.sqrt(2)), 2 if k == 3 else 1)

# --- ejemplo 8.1: carga cuasiestática (HIPÓTESIS) -----------------------
m_bat, n_ax = 0.25, 8.0     # kg y g: valores de ejemplo
f_lim = m_bat * n_ax * L.G0
r["ej1_m"] = con(m_bat, "kg", 2)
r["ej1_n"] = con(n_ax, "g", 1)
r["ej1_f"] = con(f_lim, "N", 1)
r["ej1_f_fl"] = con(f_lim * L.FS_ESTATICO["fluencia"], "N", 1)
r["ej1_f_rot"] = con(f_lim * L.FS_ESTATICO["rotura"], "N", 1)
adm_tornillo = 40.0         # N admisibles de la unión (HIPÓTESIS)
r["ej1_adm"] = con(adm_tornillo, "N", 0)
r["ej1_ms"] = es(L.margen(adm_tornillo, f_lim,
                          L.FS_ESTATICO["rotura"]), 2)

# --- ejemplo 8.2: Miles en la meseta y en la pendiente ---------------------
for fn in (150.0, 400.0, 1200.0):
    a = float(L.asd(L.GEVS_CALIF, fn))
    k = f"{fn:.0f}"
    r[f"ej2_asd_{k}"] = con(a, "g²/Hz", 3)
    r[f"ej2_miles_{k}"] = con(L.miles(fn, 10, a), "g", 1)
    r[f"ej2_exacta_{k}"] = con(L.respuesta_rms(L.GEVS_CALIF, fn, 10),
                               "g", 1)
    r[f"ej2_3s_{k}"] = con(3 * L.miles(fn, 10, a), "g", 0)
r["ej2_f3s_400"] = con(3 * L.miles(400, 10, 0.16) * 0.05 * L.G0, "N", 0)

# --- ejemplo 8.3: choque de medio seno (HIPÓTESIS) -------------------------
pico, dur = 100.0, 1e-3
t, a = L.medio_seno(pico, dur)
fr = [100.0, 500.0, 1000.0, 3000.0]
s = L.srs(t, a, fr, 10)
r["ej3_pico"] = con(pico, "g", 0)
r["ej3_dur"] = con(dur * 1e3, "ms", 1)
for f, v in zip(fr, s):
    r[f"ej3_srs_{f:.0f}"] = con(v, "g", 0)
r["ej3_max_ratio"] = es(max(s) / pico, 2)

# --- separación: Clohessy-Wiltshire a 500 km (HIPÓTESIS: 1,5 m/s) ----------
h = 500.0
a_orb = (R_T + h) * 1e3
n = math.sqrt(MU * 1e9 / a_orb ** 3)
dv = 1.5
r["sep_dv"] = con(dv, "m/s", 1)
r["sep_T"] = con(periodo(R_T + h) / 60, "min", 1)
for tmin in (30, 45):
    x, y = L.cw(0.0, dv, n, tmin * 60)
    r[f"sep_along_{tmin}"] = con(math.hypot(x, y) / 1e3, "km", 1)
    r[f"sep_lineal_{tmin}"] = con(dv * tmin * 60 / 1e3, "km", 1)
    x, y = L.cw(dv, 0.0, n, tmin * 60)
    r[f"sep_radial_{tmin}"] = con(math.hypot(x, y) / 1e3, "km", 1)
x, y = L.cw(0.0, dv, n, periodo(R_T + h))
r["sep_along_vuelta"] = con(math.hypot(x, y) / 1e3, "km", 1)
x, y = L.cw(dv, 0.0, n, periodo(R_T + h))
r["sep_radial_vuelta"] = con(math.hypot(x, y), "m", 1)
r["sep_deriva_vuelta"] = con(3 * dv * periodo(R_T + h) / 1e3, "km", 1)

# --- muelle del dispensador (HIPÓTESIS) -----------------------------------
k_m, x_m, m_sat = 300.0, 0.30, 4.0
r["mue_k"] = con(k_m, "N/m", 0)
r["mue_x"] = con(x_m * 100, "cm", 0)
r["mue_m"] = con(m_sat, "kg", 1)
r["mue_v"] = con(L.velocidad_resorte(k_m, x_m, m_sat), "m/s", 2)
r["mue_e"] = con(0.5 * k_m * x_m ** 2, "J", 1)

# --- laboratorio -------------------------------------------------------------
lab = json.loads((REPO / "resultados/08_vibracion.json").read_text())
r["lab_fn"] = con(lab["fn"], "Hz", 0)
r["lab_q"] = es(lab["q"], 0)
r["lab_m"] = con(lab["masa_kg"], "kg", 1)
r["lab_asd"] = con(lab["asd_fn"], "g²/Hz", 2)
r["lab_miles"] = con(lab["miles"], "g", 2)
r["lab_exacta"] = con(lab["exacta"], "g", 2)
s = lab["simulacion"]
r["lab_base"] = con(s["base_rms"], "g", 2)
r["lab_sim"] = con(s["resp_rms"], "g", 2)
r["lab_pico"] = con(s["pico"], "g", 0)
r["lab_pico_sigma"] = es(s["pico_sigma"], 2)
r["lab_frac3"] = pc(s["frac_3sigma"], 2)
r["lab_3s"] = con(3 * lab["exacta"], "g", 0)
r["lab_carga"] = con(lab["carga_3sigma_N"], "N", 0)
r["lab_carga_fs"] = con(lab["carga_3sigma_N"] * L.FS_ALEATORIO["rotura"],
                        "N", 0)
bar = lab["barrido"]
err = [abs(b["miles"] / b["exacta"] - 1) for b in bar]
r["lab_err_max"] = pc(max(err), 1)
r["lab_err_f"] = con(bar[int(np.argmax(err))]["fn"], "Hz", 0)
r["lab_dif_sim"] = pc(abs(s["resp_rms"] / lab["exacta"] - 1), 1)

e11 = json.loads((REPO / "resultados/08_e11_q.json").read_text())
for f in e11["filas"]:
    r[f"e11_q{f['q']}"] = con(f["exacta"], "g", 1)
    r[f"e11_q{f['q']}_3s"] = con(3 * f["exacta"], "g", 0)

# --- ejercicios -----------------------------------------------------------------
g1 = math.sqrt(0.04 * (2000 - 20))
r["e1_grms"] = con(g1, "g", 2)
r["e1_3db"] = con(g1 * math.sqrt(2), "g", 2)
r["e1_6db"] = con(g1 * 2, "g", 2)
n2 = math.log(0.16 / 0.026) / math.log(50 / 20)
r["e2_n"] = es(n2, 2)
# e5: modos de 30 Hz y de 1500 Hz (en las pendientes)
a1500 = float(L.asd(L.GEVS_CALIF, 1500.0))
r["e5_asd1500"] = con(a1500, "g²/Hz", 4)
r["e5_miles1500"] = con(L.miles(1500, 10, a1500), "g", 2)
r["e5_exacta1500"] = con(L.respuesta_rms(L.GEVS_CALIF, 1500, 10), "g", 2)
a30 = float(L.asd(L.GEVS_CALIF, 30.0))
r["e5_asd30"] = con(a30, "g²/Hz", 4)
r["e5_miles30"] = con(L.miles(30, 10, a30), "g", 2)
r["e5_exacta30"] = con(L.respuesta_rms(L.GEVS_CALIF, 30, 10), "g", 2)
# e6: tarjeta de 0,12 kg con un modo de 300 Hz y Q = 10, 4 soportes
m6, fn6 = 0.12, 300.0
g6 = L.miles(fn6, 10, 0.16)
f6 = 3 * g6 * m6 * L.G0
r["e6_grms"] = con(g6, "g", 1)
r["e6_f"] = con(f6, "N", 1)
r["e6_f_sop"] = con(f6 / 4, "N", 1)
r["e6_ms"] = es(L.margen(30.0, f6 / 4, L.FS_ALEATORIO["rotura"]), 2)
r["e6_ms_q25"] = es(L.margen(30.0, 3 * L.miles(fn6, 25, 0.16) * m6
                             * L.G0 / 4, L.FS_ALEATORIO["rotura"]), 2)
# e8: CW con 1 m/s
for tmin in (30, 45):
    x, y = L.cw(0.0, 1.0, n, tmin * 60)
    r[f"e8_along_{tmin}"] = con(math.hypot(x, y), "m", 0)
    x, y = L.cw(1.0, 0.0, n, tmin * 60)
    r[f"e8_radial_{tmin}"] = con(math.hypot(x, y), "m", 0)
# e9: muelle
r["e9_v"] = con(L.velocidad_resorte(150.0, 0.25, 2.0), "m/s", 2)
r["e9_v6"] = con(L.velocidad_resorte(150.0, 0.25, 6.0), "m/s", 2)
# e10: frecuencia propia máxima para 60 g de pico (3σ) en la meseta
fmax = (60 / 3) ** 2 / (math.pi / 2 * 10 * 0.16)
r["e10_fmax"] = con(fmax, "Hz", 0)
r["e10_3s_100"] = con(3 * L.miles(100, 10, 0.16), "g", 1)
r["e10_3s_fmax"] = con(3 * L.miles(fmax, 10, 0.16), "g", 1)

print(json.dumps(r, ensure_ascii=False, indent=1))
