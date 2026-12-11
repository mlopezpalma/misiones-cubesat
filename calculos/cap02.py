"""Capítulo 2 — cifras de «Ingeniería de sistemas espaciales».

Márgenes de GSFC-STD-1000 Rev. I, presupuestos de masa, potencia y
datos, suma de incertidumbres y los resultados del laboratorio
(resultados/02_requisitos.json, que escribe
laboratorios/02_requisitos.py con datos INVENTADOS). Imprime un JSON
{clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import cubesat as C  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

# Datos citados (investigacion/fuentes-verificadas.md)
DATOS = {
    # GSFC-STD-1000 Rev. I (19 ago 2025), tabla 1.06-1
    "gsfc_masa_pdr": 0.10, "gsfc_masa_cdr": 0.05, "gsfc_masa_srr": 0.15,
    "gsfc_pot_b": 0.15, "gsfc_pot_c": 0.10, "gsfc_pot_lanz": 0.05,
    "gsfc_enlace_db": 3,
}


def normal_sf(z):
    """P(Z > z) de la normal estándar."""
    return 0.5 * math.erfc(z / math.sqrt(2))


r = {}
for k, v in DATOS.items():
    r[k] = pc(v, 0) if isinstance(v, float) else f"{v} dB"

# --- ejemplo 2.1 y ejercicio 3: margen de masa de un 1U --------------
f1 = C.FORMATOS["1U"]
basica, mga = 1.52, 0.18
adm = f1.masa_max_kg
prev = basica + mga
r["e1_basica"] = con(basica, "kg", 2)
r["e1_mga"] = con(mga, "kg", 2)
r["e1_adm"] = con(adm, "kg", 2)
r["e1_prev"] = con(prev, "kg", 2)
r["e1_margen_g"] = con((adm - prev) * 1e3, "g", 0)
r["e1_margen"] = pc((adm - prev) / basica, 1)
r["e1_margen_disp"] = pc((adm - prev) / adm, 1)
r["e1_mga_pc"] = pc(mga / basica, 1)

# --- ejemplo 2.2: suma de incertidumbres -----------------------------
n_el, sig = 10, 40.0            # diez elementos con σ = 40 g cada uno
r["e2_n"] = str(n_el)
r["e2_sig"] = con(sig, "g", 0)
r["e2_lin"] = con(n_el * sig, "g", 0)
r["e2_rss"] = con(math.sqrt(n_el) * sig, "g", 0)
r["e2_raiz"] = es(math.sqrt(n_el), 2)

# --- ejemplo 2.3: presupuesto de enlace de datos ---------------------
# (se calcula en el laboratorio; aquí la fórmula con números redondos)
tasa, pasos, minutos, efic = 9600, 4, 8, 0.7
cap = tasa * pasos * minutos * 60 * efic / 8 / 1e6
r["e3_tasa"] = es(tasa, 0) + " bit/s"
r["e3_cap"] = con(cap, "MB/día", 2)
r["e3_tasa_s"] = "1 Mbit/s"
r["e3_cap_s"] = con(1e6 * pasos * minutos * 60 * efic / 8 / 1e6,
                    "MB/día", 0)

# --- laboratorio (datos INVENTADOS) -----------------------------------
L = json.loads((REPO / "resultados/02_requisitos.json").read_text())
r["lab_n"] = str(L["n_requisitos"])
r["lab_malos"] = str(len(L["defectos"]))
for m, ids in L["matriz"].items():
    r[f"lab_m_{m}"] = str(len(ids))
r["lab_m_sin"] = str(L["n_requisitos"]
                     - sum(len(v) for v in L["matriz"].values()))
m = L["masa"]
r["lab_basica"] = con(m["basica_g"] / 1e3, "kg", 3)
r["lab_mga"] = con(m["mga_g"] / 1e3, "kg", 3)
r["lab_mga_pc"] = pc(m["mga_g"] / m["basica_g"], 1)
r["lab_prev"] = con(m["prevista_g"] / 1e3, "kg", 3)
r["lab_margen_g"] = con(m["margen_g"], "g", 0)
r["lab_margen"] = pc(m["margen"], 1)
mc, mcc = L["montecarlo"], L["montecarlo_correlado"]
r["lab_mc_media"] = con(mc["media_g"] / 1e3, "kg", 2)
r["lab_mc_sigma"] = con(mc["sigma_g"], "g", 0)
r["lab_mc_p95"] = con(mc["p95_g"] / 1e3, "kg", 2)
r["lab_mc_p"] = pc(mc["p_exceso"], 3)
r["lab_mcc_sigma"] = con(mcc["sigma_g"], "g", 0)
r["lab_mcc_p95"] = con(mcc["p95_g"] / 1e3, "kg", 2)
r["lab_mcc_p"] = pc(mcc["p_exceso"], 1)
p = L["potencia"]
r["lab_pgen"] = con(p["generada_w"], "W", 2)
r["lab_pcons"] = con(p["consumida_w"], "W", 2)
r["lab_pmargen"] = pc(p["margen"], 1)
d = L["datos"]
r["lab_img"] = con(d["imagen_mb"], "MB", 2)
r["lab_dgen"] = con(d["generado_mb"], "MB/día", 0)
r["lab_dcap"] = con(d["capacidad_mb"], "MB/día", 0)
r["lab_dmargen"] = pc(d["margen"], 0)
r["lab_dcarga"] = con(d["generado_mb"] - 5.0, "MB/día", 0)  # sin TM
E10 = json.loads((REPO / "resultados/02_e10_datos.json").read_text())
r["e10_paso"] = con(E10["por_paso_mb"], "MB", 0)
r["e10_pasos"] = str(E10["pasos_necesarios"])

# --- soluciones de los ejercicios -----------------------------------
# 4: potencia de un 1U
disp, cons = 2.10, 1.85
r["s4_margen"] = pc((disp - cons) / disp, 1)
# 6: cinco elementos con σ = 30 g, básica 1,70 kg, crecimiento medio
# 60 g, admisible 2,00 kg (aproximación normal)
n6, s6, mb6, g6, a6 = 5, 30.0, 1700.0, 60.0, 2000.0
s_ind, s_cor = math.sqrt(n6) * s6, n6 * s6
r["s6_ind"] = con(s_ind, "g", 1)
r["s6_cor"] = con(s_cor, "g", 0)
z_i = (a6 - mb6 - g6) / s_ind
z_c = (a6 - mb6 - g6) / s_cor
r["s6_zi"] = es(z_i, 2)
r["s6_zc"] = es(z_c, 2)
r["s6_pi"] = pc(normal_sf(z_i), 4)
r["s6_pc"] = pc(normal_sf(z_c), 1)
r["s6_media"] = con((mb6 + g6) / 1e3, "kg", 2)
r["s6_dist"] = con(a6 - mb6 - g6, "g", 0)
# ciclo de trabajo del transmisor del texto: 4 pasos de 6 min al día
d_tx = 4 * 6 / 1440
r["tx_min"] = con(4 * 6, "min", 0)
r["tx_ciclo"] = pc(d_tx, 1)
r["tx_media"] = con(9.0 * d_tx, "W", 2)
# 9: minutos de transmisión en banda S con 15 % de margen
gen = p["generada_w"]
sin_tx = p["consumida_w"] - 9.0 * 0.017
c_max = (gen * (1 - 0.15) - sin_tx) / 9.0
r["s9_sin"] = con(sin_tx, "W", 2)
r["s9_ciclo"] = pc(c_max, 2)
r["s9_min"] = con(c_max * 1440, "min/día", 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
