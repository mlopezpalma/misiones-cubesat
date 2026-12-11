"""Capítulo 5 — cifras de «Vida orbital y fin de misión».

Densidad de NRLMSIS 2.1 (datos/atmosfera_msis.csv), coeficiente
balístico, decaimiento de una órbita circular, vida orbital, plazos de
reentrada y los resultados del laboratorio (resultados/05_vida_orbital
.json, que escribe laboratorios/05_vida_orbital.py). Imprime un JSON
{clave: texto}. Los datos citados de fuentes van en DATOS.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import atmosfera as A  # noqa: E402
from misiones import cubesat as C  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402
from misiones.orbita import MU, R_T, periodo  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

# Datos citados (investigacion/fuentes-verificadas.md)
DATOS = {
    # IADC-02-01 Rev. 4 (2025); ISO 24113:2023
    "plazo_iadc": 25,
    # FCC 22-74; 47 CFR § 25.283(e), § 5.64 y § 97.207
    "plazo_fcc": 5, "fcc_fecha": "29 de septiembre de 2024",
    # ESA ESSB-ST-U-007 Issue 1 Rev. 1 (2025), req. 5.4.2.3.a y 5.4.1.1.a
    "plazo_esa": 5, "esa_p_disposal": 0.9,
    # NOAA SWPC: F10.7 de menos de 50 a más de 300 sfu en un ciclo
    "f107_min_swpc": 50, "f107_max_swpc": 300,
    # CanX-7 (UTIAS SFL), eoPortal: 3U de unos 3,5 kg, ~700 km, velas de
    # ~1 m² cada una (4), desplegadas en mayo de 2017, reentrada el
    # 21 de abril de 2022; sin velas, 178 años según el equipo.
    "canx7_masa": 3.5, "canx7_h": 700.0, "canx7_vela": 4.0,
    "canx7_anios_reales": 4.96, "canx7_sin_velas": 178,
}

r = {}
r["plazo_iadc"] = f"{DATOS['plazo_iadc']} años"
r["plazo_fcc"] = f"{DATOS['plazo_fcc']} años"
r["plazo_esa"] = f"{DATOS['plazo_esa']} años"
r["fcc_fecha"] = DATOS["fcc_fecha"]
r["esa_p_disposal"] = es(DATOS["esa_p_disposal"], 1)
r["f107_min_swpc"] = f"{DATOS['f107_min_swpc']} sfu"
r["f107_max_swpc"] = f"{DATOS['f107_max_swpc']} sfu"
for k, v in A.ESCENARIOS.items():
    r[f"f107_{k}"] = f"{v:.0f} sfu"
r["cd"] = es(A.CD, 1)
r["h_reentrada"] = con(A.H_REENTRADA, "km", 0)


def sci(x, dec=1):
    """3.4e-12 → «3,4·10⁻¹²» (notación del libro)."""
    e = int(math.floor(math.log10(abs(x))))
    m = x / 10 ** e
    if round(m, dec) >= 10:
        m, e = m / 10, e + 1
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{es(m, dec)}·10{sup}"


def anios(x, dec=1):
    if math.isinf(x):
        return "más de 300 años"
    if x < 1:
        return con(x * 365.25, "días", 0)
    return con(x, "años", dec)


# --- densidad y altura de escala ------------------------------------
for h in (300, 400, 500, 600, 700, 800):
    for k in A.ESCENARIOS:
        r[f"rho_{h}_{k}"] = sci(float(A.densidad(h, k))) + " kg/m³"
    r[f"ratio_{h}"] = es(float(A.densidad(h, "alto")
                              / A.densidad(h, "bajo")), 0)
for h in (200, 400, 600):
    for k in ("bajo", "alto"):
        r[f"H_{h}_{k}"] = con(A.altura_escala(h, k), "km", 0)

# fracción de la masa que es oxígeno atómico (el resto, sobre todo He y N₂)
_t = A.tabla()
for h in (400, 600, 800):
    i = list(_t["alt_km"]).index(h)
    for k in ("bajo", "alto"):
        f = _t[f"nO_{k}"][i] * 16 * 1.66053907e-27 / _t[f"rho_{k}"][i]
        r[f"fO_{h}_{k}"] = pc(f, 0)

# --- coeficiente balístico de formatos ---------------------------------
SATS = {"1U": ("1U", 2.0), "3U4": ("3U", 4.0), "3U6": ("3U", 6.0),
        "6U": ("6U", 12.0), "12U": ("12U", 24.0)}
B = {}
for k, (f, m) in SATS.items():
    fo = C.FORMATOS[f]
    area = fo.superficie_m2 / 4
    B[k] = A.coef_balistico(m, area)
    r[f"B_{k}"] = con(B[k], "kg/m²", 1)
    r[f"A_{k}"] = con(area, "m²", 4)

# --- ejemplo 5.1: decaimiento por vuelta de un 3U de 4 kg a 500 km ----
h1, b1 = 500.0, B["3U4"]
a1 = R_T + h1
v1 = math.sqrt(MU / a1)
rho1 = float(A.densidad(h1, "medio"))
acc = 0.5 * rho1 * (v1 * 1e3) ** 2 / b1
r["ej1_v"] = con(v1, "km/s", 2)
r["ej1_rho"] = sci(rho1) + " kg/m³"
r["ej1_acc"] = sci(acc) + " m/s²"
r["ej1_acc_g"] = sci(acc / 9.80665) + " g"
dvuelta = 2 * math.pi * (a1 * 1e3) ** 2 * rho1 / b1
r["ej1_dvuelta"] = con(dvuelta, "m", 1)
r["ej1_T"] = con(periodo(a1) / 60, "min", 1)
r["ej1_dia"] = con(-A.dadt(h1, b1, "medio") * 86400 * 1e3, "m", 0)
r["ej1_vueltas"] = es(86400 / periodo(a1), 2)

# --- ejemplo 5.2: aproximación exponencial frente a integración ------
for k in ("bajo", "alto"):
    num = A.vida_orbital(h1, b1, k)
    apr = A.vida_exponencial(h1, b1, k)
    r[f"ej2_num_{k}"] = anios(num, 2)
    r[f"ej2_apr_{k}"] = anios(apr, 2)
    r[f"ej2_err_{k}"] = pc(apr / num - 1, 0)
    r[f"ej2_H_{k}"] = con(A.altura_escala(h1, k), "km", 1)
r["ej2_rho_bajo"] = sci(float(A.densidad(h1, "bajo"))) + " kg/m³"
r["ej2_rho_alto"] = sci(float(A.densidad(h1, "alto"))) + " kg/m³"

# --- vida de 1U, 3U y 12U a 400, 500 y 600 km --------------------------
for k in ("1U", "3U4", "3U6", "12U"):
    for h in (400, 500, 600):
        for e in ("bajo", "alto"):
            r[f"vida_{k}_{h}_{e}"] = anios(A.vida_orbital(h, B[k], e), 1)

# --- ejemplo 5.3: vela de frenado para 5 años desde 600 km -------------
def b_para(h, plazo, escenario="medio"):
    lo, hi = 1.0, 200.0
    for _ in range(50):
        m = math.sqrt(lo * hi)
        if A.vida_orbital(h, m, escenario, dt_dias=2.0) > plazo:
            hi = m
        else:
            lo = m
    return lo


h3, m3 = 600.0, 4.0
b_obj = b_para(h3, 5.0)
area_obj = m3 / (A.CD * b_obj)
a_cuerpo = C.FORMATOS["3U"].superficie_m2 / 4
vela = 2 * (area_obj - a_cuerpo)   # placa que gira: ⟨A⟩ = área/2
r["ej3_vida_sin"] = anios(A.vida_orbital(h3, B["3U4"], "medio"), 1)
r["ej3_B"] = con(b_obj, "kg/m²", 1)
r["ej3_area"] = con(area_obj, "m²", 3)
r["ej3_vela"] = con(vela, "m²", 2)
r["ej3_lado"] = con(math.sqrt(vela) * 100, "cm", 0)
r["ej3_vida_bajo"] = anios(A.vida_orbital(h3, b_obj, "bajo"), 1)
r["ej3_vida_alto"] = anios(A.vida_orbital(h3, b_obj, "alto"), 1)

# --- CanX-7 -------------------------------------------------------------
cx_area = C.FORMATOS["3U"].superficie_m2 / 4 + DATOS["canx7_vela"] / 2
cx_b = A.coef_balistico(DATOS["canx7_masa"], cx_area)
cx_b0 = A.coef_balistico(DATOS["canx7_masa"],
                         C.FORMATOS["3U"].superficie_m2 / 4)
# mayo de 2017: unos 2,6 años antes del mínimo de diciembre de 2019
fase_cx = 11 - 2.6
cx_vida = A.vida_orbital(DATOS["canx7_h"], cx_b,
                         f107=lambda t: A.ciclo_solar(t, fase_cx))
cx_med = A.vida_orbital(DATOS["canx7_h"], cx_b, "medio")
cx_sin = {k: A.vida_orbital(DATOS["canx7_h"], cx_b0, k)
          for k in ("medio", "alto", "bajo")}
r["cx_masa"] = con(DATOS["canx7_masa"], "kg", 1)
r["cx_h"] = con(DATOS["canx7_h"], "km", 0)
r["cx_vela"] = con(DATOS["canx7_vela"], "m²", 0)
r["cx_area"] = con(cx_area, "m²", 2)
r["cx_B"] = con(cx_b, "kg/m²", 2)
r["cx_B0"] = con(cx_b0, "kg/m²", 1)
r["cx_vida_ciclo"] = anios(cx_vida, 1)
r["cx_vida_medio"] = anios(cx_med, 1)
for k, v in cx_sin.items():
    r[f"cx_sin_{k}"] = anios(v, 0)
r["cx_reales"] = con(DATOS["canx7_anios_reales"], "años", 1)
r["cx_178"] = f"{DATOS['canx7_sin_velas']} años"
r["cx_factor"] = es(cx_b0 / cx_b, 0)
r["cx_err"] = pc(cx_vida / DATOS["canx7_anios_reales"] - 1, 0)

# --- laboratorio ----------------------------------------------------------
lab = json.loads((REPO / "resultados/05_vida_orbital.json").read_text())
s = lab["satelite"]
r["lab_formato"] = s["formato"]
r["lab_masa"] = con(s["masa_kg"], "kg", 1)
r["lab_area"] = con(s["area_m2"], "m²", 4)
r["lab_B"] = con(s["B"], "kg/m²", 1)
for f in lab["curva"]:
    if f["h_km"] in (400, 500, 600, 700):
        for c in ("bajo", "alto", "ciclo_mediana", "ciclo_min",
                  "ciclo_max"):
            r[f"lab_{f['h_km']}_{c}"] = anios(f[c], 1)
for k, v in lab["altitud_limite_km"].items():
    r[f"lab_lim_{k}"] = (con(v, "km", 0) if v else
                         "por encima de 700 km")

_l = lab["altitud_limite_km"]
r["lab_dif_lim"] = con(_l["ciclo_mediana_5"] - _l["bajo_5"], "km", 0)

# --- ejercicios ------------------------------------------------------------
# e1: B de 1U 2 kg y 6U 12 kg (ya en B_1U, B_6U)
# e5: 3U de 4 kg a 450 km, escenario medio
h5 = 450.0
rho5 = float(A.densidad(h5, "medio"))
v5 = math.sqrt(MU / (R_T + h5)) * 1e3
r["e5_rho"] = sci(rho5) + " kg/m³"
r["e5_v"] = con(v5 / 1e3, "km/s", 2)
r["e5_acc"] = sci(0.5 * rho5 * v5 ** 2 / B["3U4"]) + " m/s²"
r["e5_dvuelta"] = con(2 * math.pi * ((R_T + h5) * 1e3) ** 2 * rho5
                      / B["3U4"], "m", 1)
r["e5_dia"] = con(-A.dadt(h5, B["3U4"], "medio") * 86400e3, "m", 0)
# e6: aproximación exponencial a 450 km
for k in ("bajo", "alto"):
    r[f"e6_H_{k}"] = con(A.altura_escala(h5, k), "km", 1)
    r[f"e6_rho_{k}"] = sci(float(A.densidad(h5, k))) + " kg/m³"
    r[f"e6_apr_{k}"] = anios(A.vida_exponencial(h5, B["3U4"], k), 2)
    r[f"e6_num_{k}"] = anios(A.vida_orbital(h5, B["3U4"], k), 2)
# e8: 6U de 10 kg a 550 km, vela para 5 años (medio)
m8, h8 = 10.0, 550.0
b8 = b_para(h8, 5.0)
a6 = C.FORMATOS["6U"].superficie_m2 / 4
r["e8_B0"] = con(A.coef_balistico(m8, a6), "kg/m²", 1)
r["e8_vida0"] = anios(A.vida_orbital(h8, A.coef_balistico(m8, a6),
                                     "medio"), 1)
r["e8_B"] = con(b8, "kg/m²", 1)
r["e8_area"] = con(m8 / (A.CD * b8), "m²", 3)
r["e8_vela"] = con(2 * (m8 / (A.CD * b8) - a6), "m²", 2)
r["e8_pfallo"] = pc(1 - 0.9, 0)
# e1: 6U frente a 1U
r["e1_ratio"] = es(B["6U"] / B["1U"], 2)
# e5 c): apuntando la cara de 10 × 10 cm
a_cara = 0.1 * 0.1
r["e5_ratio_cara"] = es(C.FORMATOS["3U"].superficie_m2 / 4 / a_cara,
                        2)
r["e5_dvuelta_cara"] = con(2 * math.pi * ((R_T + h5) * 1e3) ** 2 * rho5
                           / A.coef_balistico(4.0, a_cara), "m", 1)
# e9: velas de cara al flujo
cx_area9 = C.FORMATOS["3U"].superficie_m2 / 4 + DATOS["canx7_vela"]
cx_b9 = A.coef_balistico(DATOS["canx7_masa"], cx_area9)
r["e9_area"] = con(cx_area9, "m²", 2)
r["e9_B"] = con(cx_b9, "kg/m²", 2)
r["e9_vida"] = anios(A.vida_orbital(
    DATOS["canx7_h"], cx_b9, f107=lambda t: A.ciclo_solar(t, fase_cx)), 1)
# e10: proyecto (3U 4 kg, misión de 1 año, FCC: vida ≤ 1 + 5 años)
b10 = B["3U4"]
h10 = A.altitud_max(6.0, b10, "bajo")
r["e10_h"] = con(h10, "km", 0)
r["e10_vida_max"] = anios(A.vida_orbital(
    h10, b10, f107=lambda t: A.ciclo_solar(t, 5.5)), 1)
r["e10_vida_med"] = anios(A.vida_orbital(h10, b10, "medio"), 1)
lo, hi = 300.0, 700.0
for _ in range(30):   # altitud mínima: 1 año aunque llegue en el máximo
    m = (lo + hi) / 2
    v = A.vida_orbital(m, b10, f107=lambda t: A.ciclo_solar(t, 5.5),
                       dt_dias=2.0)
    lo, hi = (m, hi) if v < 1.0 else (lo, m)
r["e10_hmin"] = con(hi, "km", 0)
r["e10_vida_bajo_hmin"] = anios(A.vida_orbital(hi, b10, "bajo"), 1)
r["e10_lim_esa"] = r["lab_lim_ciclo_mediana_5"]

# e11: fases del ciclo a 550 km (resultados/05_e11_fases.json)
e11 = json.loads((REPO / "resultados/05_e11_fases.json").read_text())
v11 = e11["vidas_anios"]
r["e11_h"] = con(e11["h_km"], "km", 0)
r["e11_mediana"] = anios(e11["mediana"], 1)
r["e11_min"] = anios(min(v11), 1)
r["e11_max"] = anios(max(v11), 1)
r["e11_fase_max"] = f"{e11['fases'][v11.index(max(v11))]} años"
r["e11_fase_min"] = f"{e11['fases'][v11.index(min(v11))]} años"
r["e11_n_mas_5"] = str(sum(v > 5 for v in v11))
r["e11_n"] = str(len(v11))

print(json.dumps(r, ensure_ascii=False, indent=1))
