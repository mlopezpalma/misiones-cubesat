"""Capítulo 13 — cifras de «Actitud II: determinación y control».

Sensores (hojas de datos del LIS3MDL y del ICM-20948), TRIAD, QUEST y
MEKF (resultados/13_determinacion.json), magnetopares, ruedas, control
PD y B-dot (resultados/13_bdot.json). Imprime un JSON {clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import actitud as A  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402
from misiones.orbita import R_T, periodo  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

DATOS = {
    # JAXA, Hitomi Experience Report, 8 de junio de 2016
    "hitomi_lanz": "17 de febrero de 2016",
    "hitomi_fallo": "26 de marzo de 2016",
    "hitomi_iru": 21.7,            # °/h, sesgo estimado anómalo
    "hitomi_umbral": 1.0,          # °, diferencia STT-IRU tratada como fallo
    # ST, LIS3MDL, DocID024204 Rev 6
    "lis_ruido_mG": 3.2, "lis_ruido_z_mG": 4.1, "lis_offset_G": 1.0,
    "lis_sens": 6842,              # LSB/gauss a ±4 gauss
    # TDK, ICM-20948, DS-000189 v1.3
    "icm_nsd": 0.015,              # °/s/√Hz
    "icm_zro": 5.0,                # °/s, tolerancia inicial
    "icm_zro_t": 0.05,             # °/s/°C
    # patrón IACS del cobre recocido: 1/58 Ω·mm²/m
    "rho_cu": 1 / 58 * 1e-6,       # Ω·m
}


def sci(x, dec=1, unidad=""):
    if x == 0:
        return "0"
    e = int(math.floor(math.log10(abs(x))))
    m = x / 10 ** e
    if round(m, dec) >= 10:
        m, e = m / 10, e + 1
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{es(m, dec)}·10{sup} {unidad}".strip()


def gr(x, dec=1, suf=""):
    return f"{es(x, dec)}°{suf}"


def vtxt(v, dec=3):
    return "(" + "; ".join(es(round(x, dec) + 0.0, dec) for x in v) + ")"


r = {}
r["hitomi_lanz"] = DATOS["hitomi_lanz"]
r["hitomi_fallo"] = DATOS["hitomi_fallo"]
r["hitomi_iru"] = gr(DATOS["hitomi_iru"], 1, "/h")
r["hitomi_umbral"] = gr(DATOS["hitomi_umbral"], 0)
r["hitomi_iru_s"] = gr(DATOS["hitomi_iru"] / 3600, 4, "/s")
r["hitomi_vuelta"] = con(360 / DATOS["hitomi_iru"], "h", 1)

# --- magnetómetro -----------------------------------------------------
b_ec = A.campo_dipolo_mod(500.0)
b_po = A.campo_dipolo_mod(500.0, True)
ruido_t = DATOS["lis_ruido_mG"] * 1e-7      # 1 gauss = 10⁻⁴ T
r["lis_ruido"] = con(DATOS["lis_ruido_mG"], "mgauss", 1)
r["lis_ruido_z"] = con(DATOS["lis_ruido_z_mG"], "mgauss", 1)
r["lis_ruido_nT"] = con(ruido_t * 1e9, "nT", 0)
r["lis_offset"] = con(DATOS["lis_offset_G"], "gauss", 0)
r["lis_offset_uT"] = con(DATOS["lis_offset_G"] * 100, "μT", 0)
r["lis_sens"] = es(DATOS["lis_sens"], 0) + " LSB/gauss"
r["lis_lsb_nT"] = con(1e5 / DATOS["lis_sens"], "nT", 1)
r["b500_ec"] = con(b_ec * 1e6, "μT", 1)
r["b500_po"] = con(b_po * 1e6, "μT", 1)
r["offset_ratio"] = es(DATOS["lis_offset_G"] * 1e-4 / b_ec, 1)
r["mag_ang_ec"] = gr(math.degrees(ruido_t / b_ec), 2)
r["mag_ang_po"] = gr(math.degrees(ruido_t / b_po), 2)

# --- giróscopo -------------------------------------------------------
nsd = DATOS["icm_nsd"]
r["icm_nsd"] = es(nsd, 3) + " °/s/√Hz"
r["icm_zro"] = gr(DATOS["icm_zro"], 0, "/s")
r["icm_zro_t"] = es(DATOS["icm_zro_t"], 2) + " °/s por °C"
r["arw_10min"] = gr(nsd * math.sqrt(600), 2)
r["arw_1h"] = gr(nsd * math.sqrt(3600), 2)
r["zro_1min"] = gr(DATOS["icm_zro"] * 60, 0)
r["zro_40C"] = gr(DATOS["icm_zro_t"] * 40, 0, "/s")

# --- TRIAD y QUEST (Monte Carlo) ---------------------------------
D = json.loads((REPO / "resultados/13_determinacion.json").read_text())
r["sig_sol"] = gr(D["sig_sol_deg"], 0)
r["sig_mag"] = gr(D["mc90"]["sig_mag_deg"], 2)
for g in ("mc90", "mc20"):
    for k in ("triad_sol", "triad_mag", "quest"):
        r[f"{g}_{k}_rms"] = gr(D[g][k]["rms"], 2)
        r[f"{g}_{k}_p95"] = gr(D[g][k]["p95"], 2)
r["mc_factor"] = es(D["mc20"]["quest"]["rms"] / D["mc90"]["quest"]["rms"],
                    1)
r["mc_seno"] = es(1 / math.sin(math.radians(20)), 1)
r["mc_n"] = es(2000, 0)

# --- MEKF ---------------------------------------------------------
M = D["mekf"]
t = np.array(M["t"])
e = np.array(M["err_deg"])
sombra = np.array(M["sombra"])
sesgo = np.array(M["sesgo_deg_s"])
real = np.array(M["sesgo_real_deg_s"])
r["mekf_e0"] = gr(M["err_inicial_deg"], 0)
r["mekf_e1"] = gr(e[0], 1)
dif = np.abs(sesgo - real).max(axis=1)
k_ok = int(np.argmax(dif < 0.05))
r["mekf_t_sesgo"] = con(t[k_ok] / 60, "min", 1)
r["mekf_sesgo_real"] = vtxt(real, 1) + " °/s"
r["mekf_sesgo_fin"] = vtxt(sesgo[-1], 3) + " °/s"
luz = (~sombra) & (t > 1200)
r["mekf_err_luz"] = gr(float(np.sqrt((e[luz] ** 2).mean())), 2)
r["mekf_err_sombra"] = gr(float(np.sqrt((e[sombra & (t > 1200)] ** 2)
                                         .mean())), 2)
r["mekf_err_max_sombra"] = gr(float(e[sombra & (t > 1200)].max()), 2)
r["mekf_frac_sombra"] = pc(sombra.mean(), 0)
r["mekf_sig_giro"] = es(D["sig_giro_deg_rhz"], 3) + " °/s/√Hz"

# --- actuadores ------------------------------------------------------
# magnetopar de núcleo de aire (hipótesis de diseño del ejemplo 13.3)
N, lado, d_hilo, V = 200, 0.080, 0.20e-3, 3.3
area = lado ** 2
largo = N * 4 * lado
seccion = math.pi * (d_hilo / 2) ** 2
R_bob = DATOS["rho_cu"] * largo / seccion
I_bob = V / R_bob
m_bob = N * I_bob * area
r["bob_N"] = str(N)
r["bob_lado"] = con(lado * 1e3, "mm", 0)
r["bob_area"] = con(area * 1e4, "cm²", 0)
r["bob_hilo"] = con(d_hilo * 1e3, "mm", 2)
r["bob_V"] = con(V, "V", 1)
r["bob_largo"] = con(largo, "m", 0)
r["bob_R"] = con(R_bob, "Ω", 1)
r["bob_I"] = con(I_bob * 1e3, "mA", 0)
r["bob_P"] = con(V * I_bob, "W", 2)
r["bob_m"] = con(m_bob, "A·m²", 3)
r["bob_tau"] = sci(m_bob * b_ec, 1, "N·m")
r["rho_cu"] = sci(DATOS["rho_cu"], 2, "Ω·m")
m_max = 0.2
r["mt_max"] = con(m_max, "A·m²", 1)
r["mt_tau"] = sci(m_max * b_ec, 1, "N·m")
p500_mag = 0.01 * b_po
r["mt_margen"] = es(m_max * b_ec / p500_mag, 0)

# rueda de reacción: giro de 90° en 60 s alrededor de un eje
# transversal del 3U con perfil bang-bang
I3 = A.inercia_caja(6.0, 0.1, 0.1, 0.3405)
th, tg = math.radians(90), 60.0
alfa = 4 * th / tg ** 2
r["rw_tau"] = sci(I3[0, 0] * alfa, 2, "N·m")
r["rw_h"] = sci(I3[0, 0] * alfa * tg / 2, 2, "N·m·s")
r["rw_wmax"] = gr(math.degrees(alfa * tg / 2), 2, "/s")

# --- control PD de apuntado -------------------------------------
zeta, ts = 0.7, 60.0
wn = 4 / (zeta * ts)
kp = I3[0, 0] * wn ** 2
kd = 2 * zeta * wn * I3[0, 0]
r["pd_ts"] = con(ts, "s", 0)
r["pd_zeta"] = es(zeta, 1)
r["pd_wn"] = con(wn, "rad/s", 4)
r["pd_kp"] = sci(kp, 2, "N·m/rad")
r["pd_kd"] = sci(kd, 2, "N·m·s/rad")
r["pd_tau10"] = sci(kp * math.radians(10), 2, "N·m")
r["pd_ratio"] = es(kp * math.radians(10) / (m_max * b_ec), 0)
r["pd_sobre"] = pc(math.exp(-zeta * math.pi / math.sqrt(1 - zeta ** 2)), 1)

# --- B-dot (laboratorio) -------------------------------------------
B = json.loads((REPO / "resultados/13_bdot.json").read_text())
r["bd_w0"] = gr(B["w0_deg_s"], 1, "/s")
r["bd_mmax"] = con(B["m_max"], "A·m²", 1)
r["bd_T"] = con(B["t_orbita_s"] / 60, "min", 1)
r["bd_2n"] = gr(B["dos_n_deg_s"], 3, "/s")
r["bd_inc"] = gr(B["inc_deg"], 1)
for k, c in B["casos"].items():
    r[f"bd_{k}_t1"] = (con(c["t_1grado_min"], "min", 0)
                      if c["t_1grado_min"] else "más de cuatro órbitas")
    r[f"bd_{k}_fin"] = gr(c["w_final_deg_s"], 3, "/s")
    r[f"bd_{k}_k"] = sci(c["k"], 0, "A·m²·s/T")
r["bd_base_orb"] = es(B["casos"]["base"]["t_1grado_min"] * 60
                      / B["t_orbita_s"], 2)
E0 = 0.5 * np.radians([6.0, -5.0, 6.0]) @ I3 @ np.radians([6.0, -5.0,
                                                           6.0])
r["bd_E0"] = sci(E0, 1, "J")
r["bd_L0"] = sci(np.linalg.norm(I3 @ np.radians([6.0, -5.0, 6.0])), 1,
                 "N·m·s")
r["bd_tmin"] = con(np.linalg.norm(I3 @ np.radians([6.0, -5.0, 6.0]))
                   / (m_max * b_ec) / 60, "min", 0)

# --- ejercicios -------------------------------------------------
b1, b2 = np.array([0.0, 1, 0]), np.array([0.0, 0, 1])
r1, r2 = np.array([1.0, 0, 0]), np.array([0.0, 0, 1])
At = A.triad(b1, b2, r1, r2)
qt = A.q_de_actitud(At)
r["e5_A"] = "; ".join(vtxt(f, 0) for f in At)
r["e5_q"] = vtxt(qt, 3)
r["e5_ang"] = gr(math.degrees(2 * math.acos(qt[0])), 0)
T6 = periodo(R_T + 500)
r["e9_tau"] = sci(I3[0, 0] * 4 * math.radians(30) / 120 ** 2, 2, "N·m")
r["e9_h"] = sci(I3[0, 0] * 2 * math.radians(30) / 120, 2, "N·m·s")
r["T500"] = con(T6 / 60, "min", 1)
r["e9_alfa"] = sci(4 * math.radians(30) / 120 ** 2, 2, "rad/s²")
# ejercicio 6 b): la misma bobina con 400 espiras
N2 = 400
R2 = DATOS["rho_cu"] * N2 * 4 * lado / seccion
I2 = V / R2
r["bob400_R"] = con(R2, "Ω", 1)
r["bob400_I"] = con(I2 * 1e3, "mA", 0)
r["bob400_P"] = con(V * I2, "W", 2)
r["bob400_m"] = con(N2 * I2 * area, "A·m²", 3)

print(json.dumps(r, ensure_ascii=False, indent=1))
