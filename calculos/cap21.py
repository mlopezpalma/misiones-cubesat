"""Capítulo 21 — cifras de «Segmento terreno y operaciones».

Pasos y volumen de datos sobre la UPC, falsas alarmas de la vigilancia
de límites, el caso de LightSail y el simulador de operaciones
(resultados/21_operaciones.json, que escribe
laboratorios/21_operaciones.py; telemetría SINTÉTICA). Imprime un JSON
{clave: texto}. Los datos citados llevan su fuente en DATOS.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import operaciones as P  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

DATOS = {
    # The Planetary Society, J. Davis, 26 may 2015, y resumen del
    # taller de LightSail, 15 jul 2015
    "ls_lanz": "20 de mayo de 2015", "ls_ultimo": "22 de mayo",
    "ls_baliza_s": 15, "ls_mb": 32, "ls_vela": "7 de junio",
    # NASA JPL, 12 may 2023
    "lf_lanz": "11 de diciembre de 2022", "lf_fin": "12 de mayo de 2023",
    # CDS Rev. 14.1, § 2.4.4 y 2.4.5
    "despliegue_min": 30, "rf_min": 45,
}

r = {k: (str(v) if isinstance(v, int) else v) for k, v in DATOS.items()}
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def cient(x, dec=1):
    """3.6e-9 → «3,6·10⁻⁹»; los valores ≥ 0,01, con dos decimales."""
    if x >= 0.01:
        return es(x, 2)
    e = math.floor(math.log10(x))
    return f"{es(x / 10 ** e, dec)}·10" + str(e).translate(SUP)
L = json.loads((REPO / "resultados/21_operaciones.json").read_text())
pl, en, ge = L["plan"], L["enlace"], L["generado"]
dias = len(pl["cap_dia_b"])

# --- LightSail: cuántas balizas caben en dos días -------------------
n2 = 2 * 86400 / DATOS["ls_baliza_s"]
r["ls_balizas_2d"] = es(n2, 0)
r["ls_bytes_baliza"] = con(DATOS["ls_mb"] * 2 ** 20 / n2, "bytes", 0)
r["ls_balizas_dia"] = es(86400 / DATOS["ls_baliza_s"], 0)

# --- pasos y datos ---------------------------------------------------
r["dias"] = str(dias)
r["n_pasos"] = str(pl["n_pasos"])
r["pasos_dia"] = es(pl["n_pasos"] / dias, 1)
r["min_dia"] = con(pl["min_dia"], "min", 1)
r["tasa"] = con(en["tasa_bps"], "bit/s", 0)
r["efic"] = pc(en["eficiencia"], 0)
r["t_adq"] = con(en["t_adq_s"], "s", 0)
r["paso6"] = con(P.bytes_por_paso(360, en["tasa_bps"], en["eficiencia"],
                                  en["t_adq_s"]) / 1e3, "kB", 0)
cap = pl["cap_dia_b"]
r["cap_media"] = con(sum(cap) / dias / 1e3, "kB/día", 0)
r["cap_min"] = con(min(cap) / 1e3, "kB/día", 0)
r["cap_max"] = con(max(cap) / 1e3, "kB/día", 0)
r["hk_dia"] = con(ge["hk_b_dia"] / 1e3, "kB/día", 1)
r["hk_reg"] = con(ge["hk_b_dia"] / 1440, "bytes", 0)
r["img"] = con(ge["img_b"] / 1e3, "kB", 0)
r["img_dia"] = str(ge["img_dia"])
r["gen_dia"] = con(pl["gen_dia_b"] / 1e3, "kB/día", 0)
r["cola_fin"] = con(pl["cola_b"][-1] / 1e6, "MB", 1)
r["cola_ritmo"] = con((pl["gen_dia_b"] - sum(cap) / dias) / 1e3,
                      "kB/día", 0)
r["img_max"] = es((sum(cap) / dias - ge["hk_b_dia"]) / ge["img_b"], 1)
r["ratio_gen_cap"] = es(pl["gen_dia_b"] / (sum(cap) / dias), 2)
r["hk_frac"] = pc(ge["hk_b_dia"] / (sum(cap) / dias), 1)

# --- falsas alarmas ---------------------------------------------------
NDIA = 1440
for k in (2, 3, 4):
    for n in (1, 3):
        r[f"fa_k{k}_n{n}"] = cient(P.falsas_alarmas_dia(k, NDIA, n))
r["q3"] = es(P.q_normal(3), 5)
r["q2"] = es(P.q_normal(2), 4)
r["fa_k3_n1_anio"] = es(P.falsas_alarmas_dia(3, NDIA, 1) * 365, 0)
r["fa_k2_n3_anio"] = es(P.falsas_alarmas_dia(2, NDIA, 3) * 365, 1)
r["fa_100canales"] = es(100 * P.falsas_alarmas_dia(3, NDIA, 1), 0)
r["retraso_n3"] = con(3 * 60 / 60, "min", 0)

# --- el simulador ---------------------------------------------------
lim = L["limites"]
r["lim_v"] = con(lim["v_amarillo"], "V", 1)
r["lim_vr"] = con(lim["v_rojo"], "V", 1)
r["lim_t"] = con(lim["t_bat"], "°C", 0)
r["lim_mem"] = pc(lim["mem"] / 100, 0)
c = L["casos"]


def h(x):
    return con(x / 3600, "h", 1)


def d(x):
    return con(x / 86400, "días", 2)


b = c["bateria"]
r["bat_tend_dia"] = str(b["tendencia_dia"])
r["bat_tend_mv"] = con(b["tendencia_mv_dia"], "mV/día", 0)
r["bat_cruce_pred"] = con(b["tendencia_cruce_dia"], "días", 1)
r["bat_alarma"] = d(b["v_amarillo"])
r["bat_visto"] = d(b["v_amarillo_visto"])
r["bat_ventaja"] = con(b["v_amarillo"] / 86400 - b["tendencia_dia"],
                       "días", 1)
r["bat_vmin"] = con(b["v_min"], "V", 2)
s = c["sensor"]
r["sen_det"] = d(s["atascado"])
r["sen_visto"] = d(s["atascado_visto"])
r["sen_lat"] = h(s["atascado_visto"] - s["atascado"])
m = c["memoria"]
r["mem_alarma"] = d(m["mem"])
r["mem_visto"] = d(m["mem_visto"])
r["mem_reinicio"] = d(m["primer_reinicio"])
r["mem_margen"] = h(m["primer_reinicio"] - m["mem_visto"])
r["mem_n"] = str(m["reinicios"])
k = c["calentador"]
r["cal_v"] = d(k["v_amarillo"])
r["cal_t"] = d(k["t_bat"])
r["cal_tmax"] = con(k["t_bat_max"], "°C", 1)
r["cal_vmin"] = con(k["v_min"], "V", 2)
r["nom_vmin"] = con(c["nominal"]["v_min"], "V", 2)
r["nom_tmax"] = con(c["nominal"]["t_bat_max"], "°C", 1)
# balance del calentador: 4,5 W al sol, 3,2 W de consumo
f_sol = 1 - P.F_ECLIPSE
e_mas = (4.5 - 3.2) * f_sol * P.PERIODO_S / 3600
e_men = 3.2 * P.F_ECLIPSE * P.PERIODO_S / 3600
r["cal_emas"] = con(e_mas, "Wh", 2)
r["cal_emen"] = con(e_men, "Wh", 2)
e_mas0 = (4.5 - 2.0) * f_sol * P.PERIODO_S / 3600
e_men0 = 2.0 * P.F_ECLIPSE * P.PERIODO_S / 3600
r["nom_emas"] = con(e_mas0, "Wh", 2)
r["nom_emen"] = con(e_men0, "Wh", 2)
r["nom_dod"] = pc(e_men0 / 20.0, 1)
r["periodo"] = con(P.PERIODO_S / 60, "min", 1)
r["f_eclipse"] = pc(P.F_ECLIPSE, 1)

# --- ejercicios --------------------------------------------------------
r["e3_bytes"] = con(P.bytes_por_paso(480, 9600, 0.7, 30) / 1e3, "kB", 0)
r["e3_bytes_s"] = con(P.bytes_por_paso(480, 1e6, 0.7, 30) / 1e6, "MB", 1)
r["e4_fa"] = es(P.falsas_alarmas_dia(2.5, 2880, 1), 1)
r["e4_fa3"] = cient(P.falsas_alarmas_dia(2.5, 2880, 3))
r["e4_q"] = es(P.q_normal(2.5), 5)
a, bb, eb = P.tendencia([0, 1, 2, 3, 4], [8.05, 8.03, 8.02, 7.99, 7.97])
r["e6_b"] = con(1e3 * bb, "mV/día", 1)
r["e6_eb"] = con(1e3 * eb, "mV/día", 1)
r["e6_cruce"] = con(P.cruce(a, bb, 7.8), "días", 1)
r["e6_a"] = con(a, "V", 3)
gen6 = 40 * 1440 + 3 * 300e3
r["e7_gen"] = con(gen6 / 1e3, "kB/día", 0)
r["e7_cap"] = con(sum(cap) / dias / 1e3, "kB/día", 0)
r["e7_ok"] = "sí" if gen6 < sum(cap) / dias else "no"
r["e7_margen"] = pc(sum(cap) / dias / gen6 - 1, 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
