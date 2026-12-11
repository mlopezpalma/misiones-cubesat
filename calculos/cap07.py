"""Capítulo 7 — cifras de «El entorno espacial».

Vacío y desgasificación (criterios de la CDS), ciclos térmicos,
oxígeno atómico (NRLMSIS 2.1 y rendimiento de erosión del Kapton),
radiación (curva dosis-espesor SINTÉTICA del laboratorio y tasas de
eventos con su intervalo de Poisson). Imprime un JSON {clave: texto}.
Los datos citados van en DATOS; los de ejemplo marcados HIPÓTESIS no
son de ningún componente real.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import atmosfera as A  # noqa: E402
from misiones import entorno as E  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402
from misiones.orbita import R_T, periodo  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

DATOS = {
    # CDS Rev. 14.1, 2.1.7; ASTM E595-15 (R2021)
    "tml": 1.0, "cvcm": 0.1, "e595_t": 125, "e595_h": 24,
    "e595_p": "7·10⁻³ Pa", "e595_col": 25,
    # Kapton H: 3,0·10⁻²⁴ cm³/átomo (NASA, Banks et al.)
    "y_kapton": "3,0·10⁻²⁴ cm³/átomo",
    # ESA, Swarm: 3327 días de análisis de SEU
    "swarm_dias": 3327,
}

r = {}
r["tml"] = pc(DATOS["tml"] / 100, 1)
r["cvcm"] = pc(DATOS["cvcm"] / 100, 1)
r["e595_t"] = f"{DATOS['e595_t']} °C"
r["e595_h"] = f"{DATOS['e595_h']} h"
r["e595_p"] = DATOS["e595_p"]
r["e595_col"] = f"{DATOS['e595_col']} °C"
r["y_kapton"] = DATOS["y_kapton"]
r["swarm_dias"] = es(DATOS["swarm_dias"], 0)


def sci(x, dec=1):
    e = int(math.floor(math.log10(abs(x))))
    m = x / 10 ** e
    if round(m, dec) >= 10:
        m, e = m / 10, e + 1
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{es(m, dec)}·10{sup}"


# --- vacío: recorrido libre medio a partir de la densidad ---------------
# λ = 1/(√2·n·σ), con σ = π·d² y d ≈ 3·10⁻¹⁰ m (HIPÓTESIS de orden de
# magnitud para O y N₂) y n = ρ/m̄, m̄ ≈ 16 u (oxígeno atómico)
sigma = math.pi * (3e-10) ** 2
for h in (400, 600):
    n = float(A.densidad(h, "medio")) / (16 * 1.66053907e-27)
    r[f"lambda_{h}"] = con(1 / (math.sqrt(2) * n * sigma) / 1e3, "km", 0)
    r[f"n_{h}"] = sci(n) + " m⁻³"
r["n_suelo"] = "2,5·10²⁵ m⁻³"   # Loschmidt a 25 °C, orden de magnitud

# --- ciclos térmicos -------------------------------------------------------
for h in (400, 500, 600):
    r[f"T_{h}"] = con(periodo(R_T + h) / 60, "min", 1)
    r[f"ciclos_{h}"] = es(E.ciclos_termicos(h), 0)
r["ciclos_500_2a"] = es(E.ciclos_termicos(500, 2.0), 0)

# --- oxígeno atómico --------------------------------------------------------
for h in (300, 400, 500, 600):
    r[f"v_{h}"] = con(E.velocidad_orbital(h) / 1e3, "km/s", 2)
    for k in ("bajo", "alto"):
        r[f"nO_{h}_{k}"] = sci(float(A.oxigeno(h, k))) + " m⁻³"
        r[f"flujo_{h}_{k}"] = sci(E.flujo_oxigeno(h, k) * 1e-4) \
            + " átomos/(cm²·s)"
        fl = E.fluencia_anual(h, k)
        r[f"fluencia_{h}_{k}"] = sci(fl * 1e-4) + " átomos/cm²"
        r[f"erosion_{h}_{k}"] = con(E.erosion_um(fl), "µm", 1)
r["ratio_O_400"] = es(float(A.oxigeno(400, "alto") / A.oxigeno(400,
                                                              "bajo")), 0)
# energía de impacto de un átomo de O a 7,7 km/s
m_o = 16 * 1.66053907e-27
e_imp = 0.5 * m_o * E.velocidad_orbital(400) ** 2 / 1.602176634e-19
r["e_impacto"] = con(e_imp, "eV", 1)
# ejemplo 7.1: lámina de Kapton de 25 µm de cara al flujo a 400 km
for k in ("bajo", "alto"):
    v = E.erosion_um(E.fluencia_anual(400, k))
    r[f"ej1_vida_{k}"] = (con(25 / v * 12, "meses", 1) if v > 25
                          else con(25 / v, "años", 1))
r["ej1_factor_giro"] = es(1 / math.pi, 3)
r["ej1_erosion_giro_alto"] = con(
    E.erosion_um(E.fluencia_anual(400, "alto", 1 / math.pi)), "µm", 0)

# --- desgasificación: ejemplo 7.2 (HIPÓTESIS) --------------------------------
m_pot = 40.0    # g de resina de encapsulado
r["ej2_m"] = con(m_pot, "g", 0)
r["ej2_tml"] = con(m_pot * DATOS["tml"] / 100, "g", 2)
r["ej2_cvcm"] = con(m_pot * DATOS["cvcm"] / 100 * 1e3, "mg", 0)
# depositado sobre 10 cm² de óptica si todo el CVCM condensara allí
dep = m_pot * DATOS["cvcm"] / 100 / 10      # g/cm²
r["ej2_espesor"] = con(dep / 1.0 * 1e4, "µm", 0)   # densidad 1 g/cm³

# --- radiación: laboratorio ----------------------------------------------------
lab = json.loads((REPO / "resultados/07_dosis.json").read_text())
r["lab_anios"] = f"{lab['anios']:g} años"
r["lab_tol"] = con(lab["tolerancia_krad"], "krad", 0)
r["lab_rdm"] = es(lab["rdm"], 0)
for k, v in lab["dosis_mision_rad"].items():
    r[f"lab_d_{k.replace('.', '_')}"] = con(v / 1e3, "krad", 2)
r["lab_tmin"] = con(lab["espesor_min_mm"], "mm", 2)
r["lab_masa"] = con(lab["masa_caja_3U_kg"], "kg", 2)
r["lab_masa_1mm"] = con(lab["masa_caja_3U_1mm_kg"], "kg", 2)
d = lab["dosis_mision_rad"]
r["lab_ratio_05_2"] = es(d["0.5"] / d["2"], 0)
r["lab_ratio_2_5"] = es(d["2"] / d["5"], 1)
e11 = json.loads((REPO / "resultados/07_e11_tolerancias.json")
                 .read_text())
for f in e11:
    k = es(f["tol_krad"], 1).replace(",", "_")
    r[f"e11_t_{k}"] = con(f["t_mm"], "mm", 1)
    r[f"e11_m_{k}"] = con(f["masa_kg"], "kg", 2)

# --- tasas de eventos: ejemplo 7.3 (HIPÓTESIS) ---------------------------------
k_seu, dias = 4, 200
est, lo, hi = E.poisson_garwood(k_seu, dias)
r["ej3_k"] = str(k_seu)
r["ej3_dias"] = f"{dias} días"
r["ej3_tasa"] = con(est, "por día", 3)
r["ej3_ic"] = f"de {es(lo, 4)} a {es(hi, 3)} por día"
r["ej3_anio"] = con(est * 365.25, "al año", 1)
r["ej3_anio_hi"] = con(hi * 365.25, "al año", 0)
est0, lo0, hi0 = E.poisson_garwood(0, dias)
r["ej3_hi0"] = con(hi0 * 365.25, "al año", 1)
r["ej3_hi0_dia"] = es(hi0, 4)
r["k0_sup"] = es(E.poisson_garwood(0, 1.0)[2], 2)

# --- ejercicios ---------------------------------------------------------------
r["e1_ciclos_3a_400"] = es(E.ciclos_termicos(400, 3.0), 0)
# e5: plata (rendimiento de erosión no constante: se oxida) — conceptual
# e6: fluencia a 500 km en 2 años, cara que gira (1/π), alto y bajo
for k in ("bajo", "alto"):
    fl = E.fluencia_anual(500, k, 1 / math.pi) * 2
    r[f"e6_fl_{k}"] = sci(fl * 1e-4) + " átomos/cm²"
    r[f"e6_er_{k}"] = con(E.erosion_um(fl), "µm", 1)
# e8: 0 SEU en 90 días; 12 SEU en 365 días
for k, t in ((0, 90), (12, 365)):
    est, lo, hi = E.poisson_garwood(k, t)
    r[f"e8_{k}_tasa"] = es(est * 365.25, 1)
    r[f"e8_{k}_ic"] = (f"de {es(lo * 365.25, 1)} a "
                       f"{es(hi * 365.25, 1)} al año")
# e9: caja de 3U de 2 mm
r["e9_masa"] = con(E.masa_caja_al(100, 100, 340.5, 2.0), "kg", 2)
r["e9_frac"] = pc(E.masa_caja_al(100, 100, 340.5, 2.0) / 6.0, 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
