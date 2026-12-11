"""Capítulo 4 — cifras de «Mecánica orbital para el ingeniero de
sistemas».

Kepler, vis-viva, ecuación de Kepler, J₂ (regresión nodal, órbitas
heliosíncronas, inclinación crítica), deriva de la traza, rozamiento
de la ISS y los resultados del laboratorio
(resultados/04_propagar_iss.json, que escribe
laboratorios/04_propagar_iss.py con datos reales de CelesTrak y de la
NASA). Imprime un JSON {clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import atmosfera as AT  # noqa: E402
from misiones import cubesat as C  # noqa: E402
from misiones import orbita as O  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

# Datos citados (investigacion/fuentes-verificadas.md)
DATOS = {
    # CelesTrak / 18 SDS: números de catálogo de 5 cifras agotados
    "catalogo_fecha": "11 de julio de 2026", "catalogo_limite": 69999,
    # OEM de la NASA (JSC/FOD/TOPO), comentarios de la cabecera
    "iss_masa_kg": 477610.0, "iss_area_m2": 1378.30, "iss_cd": 2.0,
}

r = {}
r["catalogo_fecha"] = DATOS["catalogo_fecha"]
r["catalogo_limite"] = es(DATOS["catalogo_limite"], 0)

# --- constantes ------------------------------------------------------
r["mu"] = con(O.MU, "km³/s²", 4)
r["r_t"] = con(O.R_T, "km", 3)
r["j2"] = es(O.J2 * 1e3, 5) + "·10⁻³"
r["c20"] = "−" + es(-O.C20_EGM2008 * 1e4, 6) + "·10⁻⁴"
r["omega_t"] = es(O.OMEGA_T * 1e5, 6) + "·10⁻⁵ rad/s"
r["omega_sol"] = con(O.grados_por_dia(O.OMEGA_SOL), "°/día", 4)

# --- órbitas circulares ---------------------------------------------
for h in (400, 500, 600, 800):
    a = O.R_T + h
    r[f"t{h}"] = con(O.periodo(a) / 60, "min", 1)
    r[f"v{h}"] = con(O.velocidad_circular(a), "km/s", 2)
    r[f"rev{h}"] = es(O.DIA_S / O.periodo(a), 2)
r["v_suelo"] = con(O.velocidad_circular(O.R_T), "km/s", 2)
r["t_suelo"] = con(O.periodo(O.R_T) / 60, "min", 1)
r["v_rot_ecuador"] = con(O.OMEGA_T * O.R_T * 1e3, "m/s", 0)
a500 = O.R_T + 500
r["a500"] = con(a500, "km", 1)
r["dT_dh"] = con(1.5 * O.periodo(a500) / a500, "s/km", 2)
r["geo_a"] = con(O.semieje_de_periodo(2 * math.pi / O.OMEGA_T), "km",
                 0)

# --- ejemplo 4.1: órbita de transferencia 300 × 800 km ---------------
rp, ra = O.R_T + 300, O.R_T + 800
a, e = (rp + ra) / 2, (ra - rp) / (ra + rp)
r["e41_a"] = con(a, "km", 1)
r["e41_e"] = es(e, 4)
r["e41_vp"] = con(O.vis_viva(rp, a), "km/s", 3)
r["e41_va"] = con(O.vis_viva(ra, a), "km/s", 3)
r["e41_vc300"] = con(O.velocidad_circular(rp), "km/s", 3)
r["e41_vc800"] = con(O.velocidad_circular(ra), "km/s", 3)
r["e41_dv1"] = con((O.vis_viva(rp, a) - O.velocidad_circular(rp))
                   * 1e3, "m/s", 1)
r["e41_dv2"] = con((O.velocidad_circular(ra) - O.vis_viva(ra, a))
                   * 1e3, "m/s", 1)
r["e41_t"] = con(O.periodo(a) / 60, "min", 1)
r["e41_th"] = con(O.periodo(a) / 120, "min", 1)
r["e41_hrel"] = es(rp * O.vis_viva(rp, a), 1)
r["e41_hrel2"] = es(ra * O.vis_viva(ra, a), 1)

# --- ejemplo 4.2: ecuación de Kepler (misma órbita, M = 90°) ----------
m = math.radians(90.0)
it, ex = [], m
for _ in range(4):
    ex = ex - (ex - e * math.sin(ex) - m) / (1 - e * math.cos(ex))
    it.append(math.degrees(ex))
nu = O.verdadera_de_excentrica(math.radians(it[-1]), e)
r["e42_E1"] = con(it[0], "°", 6)
r["e42_E2"] = con(it[1], "°", 6)
r["e42_E3"] = con(it[2], "°", 6)
r["e42_nu"] = con(math.degrees(nu), "°", 3)
rr = a * (1 - e * math.cos(math.radians(it[-1])))
r["e42_r"] = con(rr, "km", 1)
r["e42_h"] = con(rr - O.R_T, "km", 1)
r["e42_t"] = con(O.periodo(a) / 4 / 60, "min", 2)

# --- J2 --------------------------------------------------------------
iss_i = math.radians(51.63)
a_iss = O.R_T + 420
dW, dw, dM = O.tasas_j2(a_iss, 0.0, iss_i)
r["iss_draan"] = con(O.grados_por_dia(dW), "°/día", 2)
r["iss_dargp"] = con(O.grados_por_dia(dw), "°/día", 2)
r["iss_ciclo_nodo"] = con(360 / abs(O.grados_por_dia(dW)), "días", 0)
r["draan_ecuat"] = con(O.grados_por_dia(
    O.tasas_j2(a500, 0, 0.0)[0]), "°/día", 2)
for h in (400, 500, 600, 800):
    r[f"sso{h}"] = con(math.degrees(O.inclinacion_heliosincrona(h)),
                       "°", 2)
r["i_critica"] = con(math.degrees(math.asin(math.sqrt(0.8))), "°", 2)
r["i_critica2"] = con(180 - math.degrees(math.asin(math.sqrt(0.8))),
                      "°", 2)
i_sso = O.inclinacion_heliosincrona(500)
r["traza500"] = con(O.deriva_traza_km(500, i_sso), "km", 0)
r["traza500_deg"] = con(math.degrees(
    (O.OMEGA_T - O.tasas_j2(a500, 0, i_sso)[0]) * O.periodo(a500)),
    "°", 2)
r["sin_j2_deg"] = con(math.degrees(O.OMEGA_T * O.periodo(a500)), "°",
                      2)
r["k_j2_500"] = es(1.5 * O.J2 * (O.R_T / a500) ** 2 * 1e3, 3) + "·10⁻³"

# --- rozamiento: ISS frente a un CubeSat (área media de Cauchy) ------
b_iss = DATOS["iss_cd"] * DATOS["iss_area_m2"] / DATOS["iss_masa_kg"]
f1u = C.FORMATOS["1U"]
b_1u = AT.CD * f1u.superficie_m2 / 4 / f1u.masa_max_kg
r["iss_masa"] = con(DATOS["iss_masa_kg"] / 1e3, "t", 1)
r["iss_area"] = con(DATOS["iss_area_m2"], "m²", 1)
r["iss_cdam"] = es(b_iss * 1e3, 2) + "·10⁻³ m²/kg"
r["cub_cdam"] = es(b_1u * 1e3, 2) + "·10⁻³ m²/kg"
r["cub_iss"] = es(b_1u / b_iss, 1)

# --- laboratorio (datos reales) --------------------------------------
L = json.loads((REPO / "resultados/04_propagar_iss.json").read_text())
om = L["omm"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_es(iso):
    """'2026-12-09T21:44:06' -> '9 de diciembre de 2026 a las 21:44'."""
    a, m, d = iso[:10].split("-")
    return (f"{int(d)} de {MESES[int(m) - 1]} de {a} a las "
            f"{iso[11:16]}")


r["lab_epoca"] = fecha_es(om["EPOCH"])
r["lab_n_rev"] = es(om["MEAN_MOTION"], 8)
r["lab_e"] = es(om["ECCENTRICITY"], 7)
r["lab_i"] = con(om["INCLINATION"], "°", 4)
r["lab_a"] = con(L["a_km"], "km", 1)
r["lab_h"] = con(L["a_km"] - O.R_T, "km", 0)
r["lab_oem_ini"] = fecha_es(L["oem_inicio"])
r["lab_oem_fin"] = fecha_es(L["oem_fin"])
r["lab_oem_n"] = es(L["oem_n"], 0)
r["lab_n"] = es(len(L["serie"]), 0)
r["lab_nodo_oem"] = con(L["deriva_nodo_oem_deg_dia"], "°/día", 3)
r["lab_nodo_j2"] = con(L["deriva_nodo_j2_deg_dia"], "°/día", 3)
r["lab_nodo_dif"] = es(100 * abs(L["deriva_nodo_oem_deg_dia"]
                                 / L["deriva_nodo_j2_deg_dia"] - 1),
                       1) + " %"


def en(d):
    return min(L["serie"], key=lambda s: abs(s["dias"] - d))


for d in (0, 1, 3, 5):
    f = en(d)
    r[f"lab_sgp4_{d}"] = con(f["SGP4"], "km", 1)
    r[f"lab_kep_{d}"] = con(f["Kepler"], "km", 0)
    r[f"lab_j2_{d}"] = con(f["Kepler+J2"], "km", 0)
rad, alo, nor = en(3)["SGP4_ric"]
r["lab_ric3_r"] = con(abs(rad), "km", 2)
r["lab_ric3_t"] = con(abs(alo), "km", 2)
r["lab_ric3_n"] = con(abs(nor), "km", 2)
r["lab_kep_dia"] = con(en(1)["Kepler"], "km", 0)
# separación máxima entre el plano quieto y el real tras un día
r["lab_nodo_km"] = con(abs(math.radians(L["deriva_nodo_j2_deg_dia"]))
                       * L["a_km"]
                       * math.sin(math.radians(om["INCLINATION"])),
                       "km", 0)

# decaimiento por rozamiento a partir de MEAN_MOTION_DOT del OMM
# (el campo es ṅ/2 en rev/día², convención del TLE)
n = om["MEAN_MOTION"] * 2 * math.pi / O.DIA_S
ndot = 2 * om["MEAN_MOTION_DOT"] * 2 * math.pi / O.DIA_S ** 2
r["lab_ndot"] = es(om["MEAN_MOTION_DOT"] * 1e5, 3) + "·10⁻⁵ rev/día²"
dadt = -2 / 3 * L["a_km"] / n * ndot
r["lab_dadt"] = con(-dadt * 1e3 * O.DIA_S, "m/día", 0)
r["lab_drag3"] = con(0.5 * ndot * (3 * O.DIA_S) ** 2 * L["a_km"], "km",
                     0)

# --- cifras sueltas del texto ------------------------------------------
r["crec_r"] = pc((O.R_T + 800) / (O.R_T + 400) - 1, 0)
r["crec_t"] = pc(O.periodo(O.R_T + 800) / O.periodo(O.R_T + 400) - 1, 0)
r["achat_km"] = con(O.R_T * O.F_T, "km", 0)
C30_EGM2008 = 0.957161207093473e-06          # ICGEM, EGM2008
r["j2_j3"] = es(O.J2 / (math.sqrt(7) * C30_EGM2008), 0)
r["polo_400"] = con(math.degrees(O.inclinacion_heliosincrona(400)) - 90,
                    "°", 0)
r["polo_800"] = con(math.degrees(O.inclinacion_heliosincrona(800)) - 90,
                    "°", 0)
r["latmax500"] = con(180 - math.degrees(i_sso), "°", 1)
# giro TEME–GCRS en la época, calculado con Skyfield en el laboratorio
L0 = json.loads((REPO / "resultados/04_propagar_iss.json").read_text())
r["precesion"] = con(L0["giro_teme_gcrs_deg"], "°", 2)
r["prec_km"] = con(math.radians(L0["giro_teme_gcrs_deg"])
                   * L0["a_km"], "km", 0)
r["dn_1e5_km"] = con(2 * math.pi * a500 * O.DIA_S / O.periodo(a500)
                     * 1e-5, "km", 0)
r["lab_horas_antes"] = con(0.4 * 24, "h", 1)

# --- soluciones de los ejercicios -----------------------------------
# 1: órbita circular de 550 km
a = O.R_T + 550
r["s1_a"] = con(a, "km", 1)
r["s1_t"] = con(O.periodo(a) / 60, "min", 2)
r["s1_v"] = con(O.velocidad_circular(a), "km/s", 3)
r["s1_rev"] = es(O.DIA_S / O.periodo(a), 2)
r["s1_nrev"] = str(int(O.DIA_S // O.periodo(a)))
# 2: energía en el perigeo y el apogeo de la transferencia
rp, ra = O.R_T + 300, O.R_T + 800
at = (rp + ra) / 2
for k, rr_ in (("p", rp), ("a", ra)):
    v = O.vis_viva(rr_, at)
    r[f"s2_eps_{k}"] = con(v * v / 2 - O.MU / rr_, "km²/s²", 3)
r["s2_eps"] = con(-O.MU / (2 * at), "km²/s²", 3)
# 5: a = 7500 km, e = 0,1
a, e = 7500.0, 0.1
n = O.movimiento_medio(a)
r["s5_t"] = con(O.periodo(a) / 60, "min", 2)
r["s5_hp"] = con(a * (1 - e) - O.R_T, "km", 1)
r["s5_ha"] = con(a * (1 + e) - O.R_T, "km", 1)
m = n * 20 * 60
ex = O.resolver_kepler(m, e)
r["s5_m"] = con(math.degrees(m), "°", 3)
r["s5_E"] = con(math.degrees(ex), "°", 3)
r["s5_nu"] = con(math.degrees(O.verdadera_de_excentrica(ex, e)), "°",
                 3)
r["s5_r"] = con(a * (1 - e * math.cos(ex)), "km", 1)
r["s5_h"] = con(a * (1 - e * math.cos(ex)) - O.R_T, "km", 1)
r700 = O.R_T + 700
e_c = math.acos((1 - r700 / a) / e)
r["s5_Ec"] = con(math.degrees(e_c), "°", 2)
r["s5_tbajo"] = con(2 * (e_c - e * math.sin(e_c)) / n / 60, "min", 1)
# 6: heliosíncronas de 450 y 700 km y deriva de la hora del nodo
i450 = O.inclinacion_heliosincrona(450)
i700 = O.inclinacion_heliosincrona(700)
r["s6_i450"] = con(math.degrees(i450), "°", 2)
r["s6_i700"] = con(math.degrees(i700), "°", 2)
d = (O.grados_por_dia(O.tasas_j2(O.R_T + 450, 0, i700)[0])
     - O.grados_por_dia(O.OMEGA_SOL))
r["s6_drel"] = con(d, "°/día", 4)
r["s6_min_mes"] = con(d * 30 * 4, "min", 1)
# 8: n = 15,2 rev/día y MEAN_MOTION_DOT = 1,2·10⁻⁴ rev/día²
n8 = 15.2 * 2 * math.pi / O.DIA_S
a8 = (O.MU / n8 ** 2) ** (1 / 3)
nd8 = 2 * 1.2e-4 * 2 * math.pi / O.DIA_S ** 2
r["s8_a"] = con(a8, "km", 1)
r["s8_h"] = con(a8 - O.R_T, "km", 0)
r["s8_dadt"] = con(2 / 3 * a8 / n8 * nd8 * 1e3 * O.DIA_S, "m/día", 0)
x8 = 0.5 * nd8 * (2 * O.DIA_S) ** 2 * a8
r["s8_x"] = con(x8, "km", 1)
r["s8_seg"] = con(x8 / O.velocidad_circular(a8), "s", 1)
# 9: 3 km a lo largo de la traza a 500 km
d_h = O.distancia_oblicua(500, 0)
r["s9_seg"] = con(3 / O.velocidad_circular(a500), "s", 2)
r["s9_dhor"] = con(d_h, "km", 0)
r["s9_ang_h"] = con(math.degrees(3 / d_h), "°", 3)
r["s9_ang_z"] = con(math.degrees(3 / 500), "°", 2)
# 10: doble corrección de J₂ (laboratorios/04_e10_doble_j2.py)
E10 = json.loads((REPO / "resultados/04_e10_doble_j2.json")
                 .read_text())
r["s10_err1"] = con(E10["1"]["error_km"], "km", 0)
r["s10_err3"] = con(E10["3"]["error_km"], "km", 0)
r["s10_t1"] = con(E10["1"]["ric_km"][1], "km", 0)
r["s10_dn"] = es(E10["dm_sobre_n"] * 1e4, 2) + "·10⁻⁴"
r["s10_x"] = con(2 * math.pi * L["a_km"] * om["MEAN_MOTION"]
                 * E10["dm_sobre_n"], "km", 0)
# 11: heliosíncrona de 520 km vista desde Barcelona (41,4° N)
a11 = O.R_T + 520
i11 = O.inclinacion_heliosincrona(520)
lam = O.angulo_central_max(520, 10)
dl = math.degrees((O.OMEGA_T - O.tasas_j2(a11, 0, i11)[0])
                  * O.periodo(a11))
r["s11_i"] = con(math.degrees(i11), "°", 2)
r["s11_t"] = con(O.periodo(a11) / 60, "min", 2)
r["s11_dl"] = con(dl, "°", 2)
r["s11_dl_km"] = con(math.radians(dl) * O.R_T, "km", 0)
r["s11_lam"] = con(math.degrees(lam), "°", 2)
r["s11_sep41"] = con(math.radians(dl) * O.R_T
                     * math.cos(math.radians(41.4)), "km", 0)
r["s11_ancho"] = con(2 * lam * O.R_T, "km", 0)
r["s11_pasos"] = es(2 * 2 * math.degrees(lam)
                    / (dl * math.cos(math.radians(41.4))), 1)

# ángulos sin espacio antes del símbolo de grado
r = {k: v.replace(" °", "°") for k, v in r.items()}
print(json.dumps(r, ensure_ascii=False, indent=1))
