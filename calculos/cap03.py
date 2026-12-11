"""Capítulo 3 — cifras de «Normativa y responsabilidad».

Datos de la Res. 32 (CMR-19) y de los plazos de reentrada, la huella
de visibilidad y la densidad de flujo de potencia en tierra (por qué
la radio espacial es internacional), el calendario regulatorio de una
misión de ejemplo y los resultados del laboratorio
(resultados/03_decision_regulatoria.json, casos INVENTADOS).
Imprime un JSON {clave: texto}.
"""
import json
import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import orbita as O  # noqa: E402
from misiones.formato import con, es  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

# Datos citados (investigacion/fuentes-verificadas.md)
DATOS = {
    # Res. 32 (CMR-19), resuelve 1.2, 1.3 y nota 1; anexo, puntos 4 y 5
    "r32_anios": 3, "r32_sat": 10, "r32_masa_kg": 100,
    "r32_notif_meses": 2, "r32_coment_meses": 4,
    # IADC-02-01 Rev. 4 (2025); FCC 22-74, 47 CFR § 25.283(e);
    # ESA ESSB-ST-U-007
    "iadc_anios": 25, "fcc_anios": 5,
    # Convenios de la ONU
    "ost_anio": 1967, "resp_anio": 1972, "reg_vigor": "15 de septiembre "
                                                      "de 1976",
}

r = {}
for k, v in DATOS.items():
    r[k] = str(v)

# --- huella de visibilidad ---------------------------------------------
for h in (400, 500, 600):
    for el in (0, 10):
        lam = O.angulo_central_max(h, el)
        r[f"diam{h}_{el}"] = con(2 * lam * O.R_T, "km", 0)
        r[f"frac{h}_{el}"] = es(100 * O.fraccion_area_visible(h, el), 1) \
            + " %"
        r[f"dist{h}_{el}"] = con(O.distancia_oblicua(h, el), "km", 0)
r["rad500_10"] = con(O.angulo_central_max(500, 10) * O.R_T, "km", 0)
r["lam500_0"] = con(math.degrees(O.angulo_central_max(500, 0)), "°", 1)
r["area500_0"] = es(4 * math.pi * O.R_T ** 2
                    * O.fraccion_area_visible(500, 0) / 1e6, 1) \
    + " millones de km²"

# --- densidad de flujo de potencia en tierra ---------------------------
# 1 W con antena isótropa (dato del ejemplo, no de un equipo)


def dfp_dbw(p_w, d_km, g_dbi=0.0):
    """dB(W/m²) a distancia d de un emisor de p_w con ganancia g."""
    s = p_w * 10 ** (g_dbi / 10) / (4 * math.pi * (d_km * 1e3) ** 2)
    return 10 * math.log10(s)


d_z, d_h = O.distancia_oblicua(500, 90), O.distancia_oblicua(500, 0)
r["dfp_z"] = es(dfp_dbw(1, d_z), 1) + " dB(W/m²)"
r["dfp_h"] = es(dfp_dbw(1, d_h), 1) + " dB(W/m²)"
r["dfp_dif"] = con(dfp_dbw(1, d_z) - dfp_dbw(1, d_h), "dB", 1)

# --- calendario de una misión de ejemplo (fechas inventadas) ----------


def mas_meses(d, m):
    a, mm = divmod(d.month - 1 + m, 12)
    return date(d.year + a, mm + 1, min(d.day, 28))


def fecha(d):
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio",
             "julio", "agosto", "septiembre", "octubre", "noviembre",
             "diciembre"]
    return f"{d.day} de {meses[d.month - 1]} de {d.year}"


lanz = date(2028, 3, 15)
fin = mas_meses(lanz, 24)
r["cal_lanz"] = fecha(lanz)
r["cal_notif"] = fecha(mas_meses(lanz, DATOS["r32_notif_meses"]))
r["cal_r32"] = fecha(mas_meses(lanz, 12 * DATOS["r32_anios"]))
r["cal_fin"] = fecha(fin)
r["cal_fcc"] = fecha(mas_meses(fin, 12 * DATOS["fcc_anios"]))
r["cal_iadc"] = fecha(mas_meses(fin, 12 * DATOS["iadc_anios"]))
r["cal_vida_max"] = con(2 + DATOS["fcc_anios"], "años", 0)

# --- laboratorio (casos INVENTADOS) -----------------------------------
L = json.loads((REPO / "resultados/03_decision_regulatoria.json")
               .read_text())
r["lab_n"] = str(len(L["casos"]))
r["lab_af_si"] = str(L["cuenta_aficionado"]["sí"])
r["lab_af_no"] = str(L["cuenta_aficionado"]["no"])
r["lab_af_dud"] = str(L["cuenta_aficionado"]["dudoso"])
r["lab_r32"] = str(L["res32_si"])
r["lab_c5"] = str(L["cumplen_5"])
r["lab_c25"] = str(L["cumplen_25"])

E10 = json.loads((REPO / "resultados/03_e10_regla_reentrada.json")
                 .read_text())
r["e10_cumplen"] = str(E10["cumplen"])
r["e10_n5"] = str(sum(1 for k, v in E10.items()
                      if k != "cumplen" and v["plazo"] == 5))

# --- soluciones de los ejercicios --------------------------------------
# 5: 2 W con 0 dBi a 500 km, cenit frente a 10° de elevación
r["s5_z"] = es(dfp_dbw(2, d_z), 1) + " dB(W/m²)"
d10 = O.distancia_oblicua(500, 10)
r["s5_10"] = es(dfp_dbw(2, d10), 1) + " dB(W/m²)"
r["s5_d10"] = con(d10, "km", 0)
r["s5_dif"] = con(dfp_dbw(2, d_z) - dfp_dbw(2, d10), "dB", 1)
r["s5_wm2"] = es(2 / (4 * math.pi * (d_z * 1e3) ** 2) * 1e12, 2) \
    + "·10⁻¹² W/m²"
# 6: lanzamiento el 1 de octubre de 2027, misión de 18 meses
l6 = date(2027, 10, 1)
f6 = mas_meses(l6, 18)
r["s6_notif"] = fecha(mas_meses(l6, 2))
r["s6_r32"] = fecha(mas_meses(l6, 36))
r["s6_fin"] = fecha(f6)
r["s6_fcc"] = fecha(mas_meses(f6, 60))
r["s6_iadc"] = fecha(mas_meses(f6, 300))
# 9: vidas tras el fin de misión de tres diseños (dato del enunciado)
for k, v in (("a", 3.5), ("b", 12.0), ("c", 40.0)):
    r[f"s9_{k}_5"] = "sí" if v <= 5 else "no"
    r[f"s9_{k}_25"] = "sí" if v <= 25 else "no"

r = {k: v.replace(" °", "°") for k, v in r.items()}
print(json.dumps(r, ensure_ascii=False, indent=1))
