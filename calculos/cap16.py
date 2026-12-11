"""Capítulo 16 — cifras de «Comunicaciones I: el enlace».

Bandas (datos citados en DATOS), física del enlace (espacio libre,
ruido, Eb/N₀, Shannon, Doppler) y resultados del laboratorio
(resultados/16_balance.json y 16_e11_banda_x.json). Imprime un JSON
{clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import enlace as E  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def cien(x, dec=1, unidad=""):
    """Notación científica del libro: 4,9·10⁻¹⁵ W."""
    e = math.floor(math.log10(abs(x)))
    t = f"{es(x / 10 ** e, dec)}·10{str(e).translate(SUP)}"
    return f"{t} {unidad}".strip()

# Datos citados (investigacion/fuentes-verificadas.md)
DATOS = {
    # IARU, «Amateur Satellites Short Info Paper» (2019), tabla de
    # atribuciones del Reglamento de Radiocomunicaciones y planes de
    # banda de la IARU
    "b_vhf": "144–146 MHz", "b_vhf_r1": "145,8–146 MHz",
    "b_uhf": "435–438 MHz", "b_l": "1260–1270 MHz",
    "b_s_af": "2400–2450 MHz", "b_x_af": "10,45–10,5 GHz",
    # ITU-R, Handbook on Small Satellites (2023), § 4.1.3 y 4.1.4
    "b_res32": "137,025–138 MHz y 148–149,9 MHz",
    "b_s_sub": "2025–2110 MHz", "b_s_baj": "2200–2290 MHz",
    # Informe ITU-R SA.2573-0 (09/2026), § 2.2
    "b_x_eess": "8025–8400 MHz",
    # IARU: formulario de coordinación v40, en vigor desde 2020-05-15
    "iaru_form": "v40", "iaru_desde": "15 de mayo de 2020",
}

r = dict(DATOS)
L = json.loads((REPO / "resultados/16_balance.json").read_text())
U = L["enlaces"]["uhf_bajada"]
V = L["enlaces"]["vhf_subida"]
S = L["enlaces"]["s_bajada"]
pu, pv, ps = U["parametros"], V["parametros"], S["parametros"]
H = L["h_km"]
r["h"] = con(H, "km", 0)
r["kb_db"] = con(E.K_B_DB, "dBW/(K·Hz)", 1)

# --- antenas: longitud de un dipolo de media onda -------------------
for k, f in (("vhf", 145.9e6), ("uhf", 437e6), ("s", 2250e6),
             ("x", 8200e6)):
    r[f"lam2_{k}"] = con(E.longitud_onda(f) / 2 * 100, "cm", 1)
    r[f"lam_{k}"] = con(E.longitud_onda(f) * 100, "cm", 1)

# --- distancia y espacio libre ----------------------------------------
for el in (5, 30, 90):
    r[f"d{el}"] = con(float(E.distancia_oblicua(H, el)), "km", 0)
r["d0"] = con(float(E.distancia_oblicua(H, 0)), "km", 0)
d5 = float(E.distancia_oblicua(H, 5))
d90 = float(E.distancia_oblicua(H, 90))
r["lfs_rango"] = es(20 * math.log10(d5 / d90), 1) + " dB"
for k, f in (("vhf", 145.9e6), ("uhf", 437e6), ("s", 2250e6)):
    r[f"lfs5_{k}"] = con(float(E.perdida_espacio_libre(d5, f)), "dB", 1)
r["lfs_s_uhf"] = es(20 * math.log10(2250 / 437), 1) + " dB"

# --- entrada: potencia recibida en UHF a 5° ----------------------------
b5 = U["balance"]["5"]
prx = b5["pire_dbw"] - b5["perdidas_db"] + pu["g_rx_dbi"]
r["prx_dbw"] = con(prx, "dBW", 1)
r["prx_w"] = cien(10 ** (prx / 10), 1, "W")
n_b = E.K_B * pu["t_sis"] * 25e3
r["ruido_25k_w"] = cien(n_b, 1, "W")
r["snr_25k"] = con(prx - 10 * math.log10(n_b), "dB", 1)

# --- ruido -------------------------------------------------------------
r["kt0"] = con(10 * math.log10(E.K_B * E.T0), "dBW/Hz", 1)
r["t_nf1"] = con(float(E.t_receptor(1.0)), "K", 0)
r["t_nf3"] = con(float(E.t_receptor(3.0)), "K", 0)
r["tsis_uhf"] = con(pu["t_sis"], "K", 0)
r["tsis_vhf"] = con(pv["t_sis"], "K", 0)
r["tsis_s"] = con(ps["t_sis"], "K", 0)
# ejemplo 16.2: cable de 2 dB antes o después del LNA
t_antes = float(E.t_sistema(300.0, 1.0, 2.0))
t_despues = 300.0 + float(E.t_receptor(1.0)) + (
    float(E.lineal(2.0)) - 1) * E.T0 / float(E.lineal(25.0))
r["ej2_t_antes"] = con(t_antes, "K", 0)
r["ej2_t_despues"] = con(t_despues, "K", 0)
r["ej2_dif"] = con(10 * math.log10(t_antes / t_despues), "dB", 1)
r["ej2_tcable"] = con((float(E.lineal(2.0)) - 1) * E.T0, "K", 0)

# --- modulaciones -------------------------------------------------------
for b, k in ((1e-5, "5"), (1e-6, "6")):
    r[f"req_bpsk_{k}"] = con(E.ebn0_requerida(b, "bpsk"), "dB", 1)
    r[f"req_fsk_{k}"] = con(E.ebn0_requerida(b, "fsk_nc"), "dB", 1)
r["dif_fsk_bpsk"] = con(E.ebn0_requerida(1e-5, "fsk_nc")
                        - E.ebn0_requerida(1e-5, "bpsk"), "dB", 1)
r["shannon"] = con(E.limite_shannon(), "dB", 2)
r["shannon_bpsk"] = con(E.ebn0_requerida(1e-5, "bpsk")
                        - E.limite_shannon(), "dB", 1)

# --- el balance de la tabla (UHF a 5°) ---------------------------------
r["u_p"] = con(10 * math.log10(pu["p_tx_w"]), "dBW", 1)
r["u_gtx"] = con(pu["g_tx_dbi"], "dBi", 1)
r["u_perdtx"] = con(pu["perd_tx_db"], "dB", 1)
r["u_pire"] = con(b5["pire_dbw"], "dBW", 1)
r["u_lfs"] = con(b5["lfs_db"], "dB", 1)
r["u_atm"] = con(pu["perd_atm_db"], "dB", 1)
r["u_pol"] = con(pu["perd_pol_db"], "dB", 1)
r["u_apunt"] = con(pu["perd_apunt_db"], "dB", 1)
r["u_grx"] = con(pu["g_rx_dbi"], "dBi", 1)
r["u_tsis_db"] = con(10 * math.log10(pu["t_sis"]), "dBK", 1)
r["u_gt"] = con(b5["gt_dbk"], "dB/K", 1)
r["u_cn0"] = con(b5["cn0_dbhz"], "dB·Hz", 1)
r["u_rb_db"] = con(10 * math.log10(pu["rb"]), "dB·Hz", 1)
r["u_ebn0"] = con(b5["ebn0_db"], "dB", 1)
r["u_req"] = con(b5["ebn0_req_db"], "dB", 1)
r["u_impl"] = con(pu["perd_impl_db"], "dB", 1)
r["u_margen5"] = con(b5["margen_db"], "dB", 1)
r["u_margen30"] = con(U["balance"]["30"]["margen_db"], "dB", 1)
r["u_margen90"] = con(U["balance"]["90"]["margen_db"], "dB", 1)
r["u_ebn0_30"] = con(U["balance"]["30"]["ebn0_db"], "dB", 1)
r["u_lfs30"] = con(U["balance"]["30"]["lfs_db"], "dB", 1)
r["u_cn0_30"] = con(U["balance"]["30"]["cn0_dbhz"], "dB·Hz", 1)
r["v_margen5"] = con(V["balance"]["5"]["margen_db"], "dB", 1)
r["v_margen90"] = con(V["balance"]["90"]["margen_db"], "dB", 1)
r["v_gt"] = con(V["balance"]["5"]["gt_dbk"], "dB/K", 1)
r["v_pire"] = con(V["balance"]["5"]["pire_dbw"], "dBW", 1)
r["s_margen5"] = con(S["balance"]["5"]["margen_db"], "dB", 1)
r["s_margen90"] = con(S["balance"]["90"]["margen_db"], "dB", 1)
r["s_grx"] = con(ps["g_rx_dbi"], "dBi", 1)
r["s_gt"] = con(S["balance"]["5"]["gt_dbk"], "dB/K", 1)
r["s_haz"] = es(E.haz_parabola(2.4, ps["f_hz"]), 1) + "°"
r["s_pire"] = con(S["balance"]["5"]["pire_dbw"], "dBW", 1)
r["s_req"] = con(ps["ebn0_req"], "dB", 1)
r["u_req_fsk"] = con(pu["ebn0_req"], "dB", 1)
r["margen_min"] = con(L["margen_min_db"], "dB", 0)

# --- pasos y datos ------------------------------------------------------
r["paso45_total"] = con(U["paso45_total_s"] / 60, "min", 1)
r["u_paso45_util"] = con(U["paso45_util_s"] / 60, "min", 1)
r["s_paso45_util"] = con(S["paso45_util_s"] / 60, "min", 1)
r["u_paso45_mb"] = con(U["paso45_mbit"] / 8, "MB", 2)
r["s_paso45_mb"] = con(S["paso45_mbit"] / 8, "MB", 0)
r["s_frac_util"] = pc(S["paso45_util_s"] / S["paso45_total_s"], 0)

# --- Doppler ------------------------------------------------------------
for k, f in (("vhf", 145.9e6), ("uhf", 437e6), ("s", 2250e6),
             ("x", 8200e6)):
    r[f"dop_{k}"] = con(E.doppler_max(f, H) / 1e3, "kHz", 1)
r["v_orb"] = con(math.sqrt(E.MU / (E.R_T + H)), "km/s", 2)
r["v_rad_max"] = con(math.sqrt(E.MU / (E.R_T + H)) * E.R_T
                     / (E.R_T + H), "km/s", 2)
import numpy as np  # noqa: E402
tasas = {}
for elm in (90, 45, 15):
    t, el, d, vr = E.paso(H, elm, 0.0, n=4001)
    fd = E.doppler(437e6, vr)
    tasas[elm] = float(np.max(np.abs(np.gradient(fd, t))))
    r[f"tasa_uhf_{elm}"] = con(tasas[elm], "Hz/s", 0)
    r[f"dur_paso_{elm}"] = con((t[-1] - t[0]) / 60, "min", 1)
# ejemplo: cambio en el minuto central del paso cenital
t, el, d, vr = E.paso(H, 90, 0.0, n=4001)
fd = E.doppler(437e6, vr)
i0 = np.argmin(abs(t + 30)); i1 = np.argmin(abs(t - 30))
r["ej3_min_central"] = con(abs(fd[i1] - fd[i0]) / 1e3, "kHz", 1)
r["ej3_rel"] = es(E.doppler_max(437e6, H) / 437e6 * 1e6, 1) + " ppm"

# --- ejemplo 16.4: datos al día ------------------------------------------
N_PASOS = 4
r["ej4_npasos"] = str(N_PASOS)
r["ej4_uhf_dia"] = con(N_PASOS * U["paso45_mbit"] / 8, "MB", 1)
r["ej4_s_dia"] = con(N_PASOS * S["paso45_mbit"] / 8, "MB", 0)
r["ej4_ratio"] = es(S["paso45_mbit"] / U["paso45_mbit"], 0)

# --- Shannon: capacidad de un canal de 25 kHz a la SNR de la entrada ----
snr = 10 ** ((prx - 10 * math.log10(n_b)) / 10)
r["cap_25k"] = con(E.capacidad(25e3, snr) / 1e3, "kbit/s", 0)

# --- ejercicios ---------------------------------------------------------
d1000 = 1000.0
r["e1_vhf"] = con(float(E.perdida_espacio_libre(d1000, 145.9e6)), "dB", 1)
r["e1_s"] = con(float(E.perdida_espacio_libre(d1000, 2250e6)), "dB", 1)
r["e1_dif"] = con(20 * math.log10(2250 / 145.9), "dB", 1)
r["e2_1w"] = con(0.0, "dBW", 1)
r["e2_5w"] = con(10 * math.log10(5), "dBW", 1)
r["e2_5w_dbm"] = con(10 * math.log10(5) + 30, "dBm", 1)
r["e2_ae"] = con(float(E.area_efectiva(14.0, 437e6)), "m²", 2)
r["e2_ae_iso"] = con(float(E.area_efectiva(0.0, 437e6)) * 1e4, "cm²", 0)
r["e7_filtro"] = pc(2 * E.doppler_max(437e6, H) / 25e3, 0)
# ejercicio 9: tasa máxima en S a 5° con 3 dB de margen
m5 = S["balance"]["5"]["margen_db"]
rb_max = ps["rb"] * 10 ** ((m5 - L["margen_min_db"]) / 10)
r["e9_rbmax"] = con(rb_max / 1e6, "Mbit/s", 2)
r["e9_rb90"] = con(ps["rb"] * 10 ** ((S["balance"]["90"]["margen_db"]
                    - L["margen_min_db"]) / 10) / 1e6, "Mbit/s", 1)
# ejercicio 10: 200 MB al día
OBJ_MB = 200.0
r["e10_obj"] = con(OBJ_MB, "MB", 0)
r["e10_uhf_dias"] = es(OBJ_MB / (N_PASOS * U["paso45_mbit"] / 8), 0)
r["e10_s_pasos"] = es(OBJ_MB / (S["paso45_mbit"] / 8), 1)
# ejercicio 11: banda X
X = json.loads((REPO / "resultados/16_e11_banda_x.json").read_text())
r["x_grx"] = con(X["g_rx_dbi"], "dBi", 1)
r["x_haz"] = es(E.haz_parabola(2.4, 8200e6), 2) + "°"
r["x_m5"] = con(X["balance"]["5"]["margen_db"], "dB", 1)
r["x_m30"] = con(X["balance"]["30"]["margen_db"], "dB", 1)
r["x_m90"] = con(X["balance"]["90"]["margen_db"], "dB", 1)
r["x_util"] = con(X["paso45_util_s"] / 60, "min", 1)
r["x_mb"] = con(X["paso45_mbit"] / 8, "MB", 0)
r["x_lfs_s"] = con(20 * math.log10(8200 / 2250), "dB", 1)

# --- más claves de ejemplos y ejercicios ---------------------------------
dif2 = 10 * math.log10(t_antes / t_despues)
r["ej2_area"] = pc(10 ** (dif2 / 10) - 1, 0)
r["e6_gt_antes"] = con(14.0 - 10 * math.log10(t_antes), "dB/K", 1)
r["e6_gt_despues"] = con(14.0 - 10 * math.log10(t_despues), "dB/K", 1)
r["e5_mejora"] = con(U["balance"]["30"]["margen_db"]
                     - U["balance"]["5"]["margen_db"], "dB", 1)
r["e5_lfs_mejora"] = con(U["balance"]["5"]["lfs_db"]
                         - U["balance"]["30"]["lfs_db"], "dB", 1)
r["d5_d90"] = es(d5 / d90, 1)
r["perd_otras_u"] = con(pu["perd_atm_db"] + pu["perd_pol_db"]
                        + pu["perd_apunt_db"], "dB", 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
