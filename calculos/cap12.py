"""Capítulo 12 — cifras de «Actitud I: representación y dinámica».

Cuaterniones y ángulos de Euler, el sólido rígido (estabilidad del
giro, sumidero de energía) y el presupuesto de pares perturbadores de
un 3U. Lee resultados/12_giro_libre.json (lo escribe
laboratorios/12_giro_libre.py). Imprime un JSON {clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import actitud as A  # noqa: E402
from misiones import atmosfera as AT  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402
from misiones.orbita import MU, R_T, periodo  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

# Datos citados e hipótesis del capítulo
DATOS = {
    # IGRF-14, grado 1, 2025,0 (NOAA NCEI, igrf14coeffs.txt)
    "g10": A.G10, "g11": A.G11, "h11": A.H11,
    # Hipótesis de diseño del 3U del capítulo (no son datos medidos)
    "m_res": 0.01,        # A·m², dipolo residual supuesto
    "brazo": 0.01,        # m, distancia centro de presiones-masas
    "reflect": 0.6,       # reflectividad especular supuesta
    "cd": AT.CD,          # 2,2 (misiones/atmosfera.py)
}


def sci(x, dec=1, unidad=""):
    """1.23e-7 → «1,2·10⁻⁷ N·m» con exponente Unicode."""
    if x == 0:
        return "0"
    e = int(math.floor(math.log10(abs(x))))
    m = x / 10 ** e
    if round(m, dec) >= 10:
        m, e = m / 10, e + 1
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    t = f"{es(m, dec)}·10{sup}"
    return f"{t} {unidad}".strip()


def qtxt(q, dec=3):
    return "(" + "; ".join(es(round(x, dec) + 0.0, dec) for x in q) + ")"


def vtxt(v, dec=3):
    return "(" + "; ".join(es(round(x, dec) + 0.0, dec) for x in v) + ")"


def gr(x, dec=0, suf=""):
    """Ángulo en grados, sin espacio ante el símbolo: «120°»."""
    return f"{es(x, dec)}°{suf}"


r = {}
r["g10"] = es(DATOS["g10"], 1) + " nT"
r["g11"] = es(DATOS["g11"], 1) + " nT"
r["h11"] = es(DATOS["h11"], 1) + " nT"
r["m_res"] = sci(DATOS["m_res"], 0, "A·m²")
r["brazo"] = con(DATOS["brazo"] * 100, "cm", 0)
r["reflect"] = es(DATOS["reflect"], 1)
r["cd"] = es(DATOS["cd"], 1)

# --- 1. composición de giros (ejemplo 12.1) -----------------------
qz = A.q_eje_angulo([0, 0, 1], math.radians(90))
qx = A.q_eje_angulo([1, 0, 0], math.radians(90))
q12 = A.q_mult(qz, qx)           # primero z, luego x del cuerpo
q21 = A.q_mult(qx, qz)
r["ej1_qz"] = qtxt(qz)
r["ej1_qx"] = qtxt(qx)
r["ej1_q"] = qtxt(q12)
ang = 2 * math.acos(q12[0])
eje = q12[1:] / math.sin(ang / 2)
r["ej1_ang"] = gr(math.degrees(ang))
r["ej1_eje"] = vtxt(eje)
r["ej1_q21"] = qtxt(q21)
eje21 = q21[1:] / math.sin(math.acos(q21[0]))
r["ej1_eje21"] = vtxt(eje21)
R = A.q_a_R(q12)
for i, n in enumerate("xyz"):
    r[f"ej1_{n}c"] = vtxt(R[:, i], 0)
r["ej1_dif"] = gr(math.degrees(A.angulo_entre(q12, q21)))

# --- 2. bloqueo del cardán (ejemplo 12.2) -------------------------
Ra = A.euler321_a_R(*np.radians([30, 90, 10]))
Rb = A.euler321_a_R(*np.radians([20, 90, 0]))
Rc = A.euler321_a_R(*np.radians([50, 90, 30]))
r["ej2_dif_ab"] = sci(np.abs(Ra - Rb).max(), 0)
r["ej2_dif_ac"] = sci(np.abs(Ra - Rc).max(), 0)
# cerca del bloqueo: un giro pequeño cambia mucho los ángulos
Rd = A.euler321_a_R(*np.radians([30, 89, 10])) @ A.rot(
    1, math.radians(0.5)) @ A.rot(2, math.radians(0.5))
gd = np.degrees(A.R_a_euler321(Rd))
r["ej2_cerca"] = (f"guiñada {es(gd[0], 1)}°, cabeceo {es(gd[1], 1)}° "
                  f"y alabeo {es(gd[2], 1)}°")

# --- 3. inercias --------------------------------------------------
I3 = A.inercia_caja(6.0, 0.100, 0.100, 0.3405)
I6 = A.inercia_caja(12.0, 0.2263, 0.100, 0.366)
r["i3_x"] = con(I3[0, 0], "kg·m²", 4)
r["i3_z"] = con(I3[2, 2], "kg·m²", 4)
r["i3_ratio"] = es(I3[0, 0] / I3[2, 2], 2)
for i, n in enumerate("xyz"):
    r[f"i6_{n}"] = con(I6[i, i], "kg·m²", 4)

# --- 4. giro libre (laboratorio, parte A) -------------------------
L = json.loads((REPO / "resultados/12_giro_libre.json").read_text())
LA = L["parte_a"]
w0 = math.radians(L["w0_deg_s"])
r["w0"] = gr(L["w0_deg_s"], 0, "/s")
r["eps"] = pc(L["eps"], 1)
Ix, Iy, Iz = I6[0, 0], I6[1, 1], I6[2, 2]
# eje intermedio: x. Tasa de crecimiento λ = ω0·√((Iy−Ix)(Ix−Iz)/(IyIz))
lam = w0 * math.sqrt((Iy - Ix) * (Ix - Iz) / (Iy * Iz))
r["lam"] = con(lam, "1/s", 3)
r["t_e"] = con(1 / lam, "s", 1)
t_pred = math.log(1 / L["eps"]) / lam
r["t_pred"] = con(t_pred, "s", 0)
r["t_vuelco"] = con(LA["casos"]["0"]["t_vuelco"], "s", 0)
# nutación alrededor del mayor (y) y del menor (z)
for eje_n, (a, b, c) in (("y", (Iy, Ix, Iz)), ("z", (Iz, Ix, Iy))):
    om = w0 * math.sqrt((a - b) * (a - c) / (b * c))
    r[f"nut_{eje_n}"] = con(2 * math.pi / om, "s", 1)
der = max(c["deriva_E"] for c in LA["casos"].values())
r["deriva_E"] = sci(der, 0)
derl = max(c["deriva_L"] for c in LA["casos"].values())
r["deriva_L"] = sci(derl, 0)
r["frac_y"] = pc(LA["casos"]["1"]["frac_min"], 2)

# --- 5. sumidero de energía (parte B) -----------------------------
LB = L["parte_b"]
r["eb_teoria"] = es(LB["E_ratio_teoria"], 3)
r["eb_sim"] = es(LB["E_ratio_sim"], 3)
r["eb_t80"] = con(LB["t_90"], "s", 0)
r["eb_wf"] = gr(L["w0_deg_s"] * I3[2, 2] / I3[0, 0], 2, "/s")
r["eb_c"] = sci(LB["c"], 0, "1/s")

# --- 6. pares perturbadores de un 3U ------------------------------
A_CARA = 0.100 * 0.3405           # m², cara mayor
r["a_cara"] = con(A_CARA, "m²", 4)


def pares(h, esc="medio"):
    rr = (R_T + h) * 1e3
    v = math.sqrt(MU * 1e9 / rr)
    b_polo = A.campo_dipolo_mod(h, True)
    rho = float(AT.densidad(h, esc))
    return {
        "gg": A.par_gradiente_max(I3, h),
        "mag": DATOS["m_res"] * b_polo,
        "aero": A.par_aero_max(rho, v, A_CARA, DATOS["brazo"],
                               DATOS["cd"]),
        "srp": A.par_solar_max(A_CARA, DATOS["brazo"],
                               DATOS["reflect"]),
        "v": v, "rho": rho, "b_polo": b_polo,
        "b_ecuador": b_polo / 2}


P5 = pares(500)
r["v500"] = con(P5["v"] / 1e3, "km/s", 2)
r["b500_ec"] = con(P5["b_ecuador"] * 1e6, "μT", 1)
r["b500_polo"] = con(P5["b_polo"] * 1e6, "μT", 1)
r["b0"] = con(A.B0_T * 1e6, "μT", 2)
lat, lon = A.polo_dipolo_deg()
r["polo_lat"] = gr(lat, 1, " N")
r["polo_lon"] = gr(-lon, 1, " O")
r["inclinacion_dipolo"] = gr(90 - lat, 1)
for k in ("gg", "mag", "aero", "srp"):
    r[f"p500_{k}"] = sci(P5[k], 1, "N·m")
for esc in ("bajo", "medio", "alto"):
    p = pares(500, esc)
    r[f"rho500_{esc}"] = sci(p["rho"], 1, "kg/m³")
    r[f"p500_aero_{esc}"] = sci(p["aero"], 1, "N·m")
    p4 = pares(400, esc)
    r[f"p400_aero_{esc}"] = sci(p4["aero"], 1, "N·m")
    r[f"rho400_{esc}"] = sci(p4["rho"], 1, "kg/m³")
P4 = pares(400)
r["p400_gg"] = sci(P4["gg"], 1, "N·m")
P8 = pares(800)
r["p800_gg"] = sci(P8["gg"], 1, "N·m")
r["gg_ratio_48"] = es(P4["gg"] / P8["gg"], 2)
r["r_ratio_48"] = es(((R_T + 800) / (R_T + 400)) ** 3, 2)
r["p_rad"] = con(1360.8 / A.C_LUZ * 1e6, "μPa", 2)
r["ratio_mag_gg"] = es(P5["mag"] / P5["gg"], 1)
T5 = periodo(R_T + 500)
r["T500"] = con(T5 / 60, "min", 1)
# momento acumulado si el par mayor actuara siempre en el mismo sentido
pmax = max(P5[k] for k in ("gg", "mag", "aero", "srp"))
kmax = max(("gg", "mag", "aero", "srp"), key=lambda k: P5[k])
r["p500_mayor"] = {"gg": "el gradiente de gravedad",
                   "mag": "el magnético", "aero": "el aerodinámico",
                   "srp": "el de radiación solar"}[kmax]
H = pmax * T5
r["H_orbita"] = sci(H, 1, "N·m·s")
r["dw_orbita"] = gr(math.degrees(H / I3[2, 2]), 1, "/s")


def cruce(esc):
    """Altitud a la que el par aerodinámico iguala al de gravedad."""
    lo, hi = 250.0, 900.0
    for _ in range(60):
        m = (lo + hi) / 2
        p = pares(m, esc)
        if p["aero"] > p["gg"]:
            lo = m
        else:
            hi = m
    return m


for esc in ("bajo", "medio", "alto"):
    r[f"cruce_{esc}"] = con(cruce(esc), "km", 0)

# --- ejercicios -----------------------------------------------------
qy = A.q_eje_angulo([0, 1, 0], math.radians(60))
r["e1_q"] = qtxt(qy)
r["e1_v"] = vtxt(A.q_a_R(qy) @ np.array([1.0, 0, 0]))
r["e1_vc"] = vtxt(A.actitud(qy) @ np.array([1.0, 0, 0]))
r["e4_tau"] = sci(0.01 * 30e-6, 0, "N·m")
r["e6_w0"] = gr(5, 0, "/s")
lam6 = math.radians(5) * math.sqrt((Iy - Ix) * (Ix - Iz) / (Iy * Iz))
r["e6_lam"] = con(lam6, "1/s", 4)
r["e6_t"] = con(math.log(1 / 1e-3) / lam6, "s", 0)
r["e11_mres"] = sci(P5["gg"] / (10 * P5["b_polo"]), 1, "A·m²")
r["e11_ratio"] = es(DATOS["m_res"] / (P5["gg"] / (10 * P5["b_polo"])),
                    1)

print(json.dumps(r, ensure_ascii=False, indent=1))
