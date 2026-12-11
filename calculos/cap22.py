"""Capítulo 22 — cifras de «Gestión del proyecto».

Cronograma con Monte Carlo, riesgos y valor ganado del laboratorio
(resultados/22_proyecto.json, que escribe laboratorios/22_proyecto.py;
datos INVENTADOS), FMECA según la ECSS-Q-ST-30-02C, permanencia del
equipo y presupuesto de ejemplo. Imprime un JSON {clave: texto}.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import proyecto as PR  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

DATOS = {
    # ESA, System Margin Policy for ESA IOD CubeSat Projects,
    # TEC-SY/77/2016/POL/RW, Issue 1 Rev 0, 18 feb 2016, § 1.2
    "esa_iod_coste": "menos de 1 millón de euros",
    "esa_iod_plazo": "menos de 2 años",
    # SpaceX rideshare 2026 según fuentes secundarias (capítulo 1) [S]
    "spacex_usd_kg": 7000,
    # NASA CSLI: más de 200 misiones; siguiente convocatoria en 2028
    "csli_misiones": "más de 200", "csli_proxima": "2028",
    # UNOOSA/JAXA KiboCUBE: 9.ª convocatoria, 25 jun–31 dic 2025
    "kibo_ronda": "novena", "kibo_cierre": "31 de diciembre de 2025",
}

r = {k: (es(v, 0) if isinstance(v, int) else v) for k, v in DATOS.items()}
L = json.loads((REPO / "resultados/22_proyecto.json").read_text())


def sem(x, dec=0):
    return con(x, "semanas", dec)


r["plazo"] = sem(L["plazo"])
r["plazo_meses"] = con(L["plazo"] * 7 / 30.44, "meses", 0)
r["fin_probable"] = sem(L["fin_probable"])
r["fin_pert"] = sem(L["fin_pert"], 1)
r["media"] = sem(L["media"], 1)
r["p50"] = sem(L["p50"], 1)
r["p80"] = sem(L["p80"], 1)
r["p95"] = sem(L["p95"], 1)
r["p_plazo"] = pc(L["p_plazo"], 0)
r["p_no_plazo"] = pc(1 - L["p_plazo"], 0)
r["n_mc"] = es(L["n"], 0)
r["sesgo_fusion"] = sem(L["media"] - L["fin_pert"], 1)
r["margen_det"] = sem(L["plazo"] - L["fin_probable"])
r["colchon_p80"] = sem(L["p80"] - L["fin_probable"], 1)
ic = L["indice_criticidad"]
for t in ("F", "H", "S", "E", "C", "D"):
    r[f"ic_{t}"] = pc(ic[t], 0)
h = L["holgura"]
for t in ("C", "D", "E", "S"):
    r[f"holg_{t}"] = sem(h[t])
r["n_criticas"] = str(len(L["criticas"]))

# --- riesgos -------------------------------------------------------
tot_a = sum(v["antes"] for v in L["riesgos"].values())
tot_d = sum(v["despues"] for v in L["riesgos"].values())
for k, v in L["riesgos"].items():
    r[f"{k}_antes"] = f"{v['antes']} ({PR.nivel_riesgo(v['antes'])})"
    r[f"{k}_desp"] = f"{v['despues']} ({PR.nivel_riesgo(v['despues'])})"
r["riesgo_total_antes"] = str(tot_a)
r["riesgo_total_desp"] = str(tot_d)
r["riesgo_baja"] = pc(1 - tot_d / tot_a, 0)
r["n_altos"] = str(sum(PR.nivel_riesgo(v["antes"]) == "alto"
                       for v in L["riesgos"].values()))
r["n_altos_desp"] = str(sum(PR.nivel_riesgo(v["despues"]) == "alto"
                            for v in L["riesgos"].values()))

# --- valor ganado ----------------------------------------------------
e = L["evm"]
r["evm_sem"] = str(e["semana"])
for k in ("bac", "pv", "ev", "ac", "eac"):
    r[f"evm_{k}"] = con(e[k], "€", 0)
r["evm_sv"] = con(e["sv"], "€", 0)
r["evm_cv"] = con(e["cv"], "€", 0)
r["evm_vac"] = con(e["vac"], "€", 0)
r["evm_spi"] = es(e["spi"], 2)
r["evm_cpi"] = es(e["cpi"], 2)
r["evm_sobre"] = pc(e["eac"] / e["bac"] - 1, 0)
r["evm_retraso"] = sem(e["semana"] * (1 - e["spi"]), 1)

# --- equipo ------------------------------------------------------
for n in (2, 4, 6):
    r[f"perm_{n}"] = pc(PR.permanencia(0.25, n), 0)
r["perm_q"] = pc(0.25, 0)

# --- FMECA de ejemplo ------------------------------------------------
FMECA = [("antena", "La antena no se despliega", "crítica", 0.05),
         ("bateria", "La batería se abre en el dispensador",
          "catastrófica", 1e-4),
         ("sensor", "Falla un sensor de temperatura", "menor", 0.02),
         ("camara", "La cámara se degrada por la radiación", "mayor", 0.2),
         ("seu", "Reinicio por un evento único, recuperado", "menor",
          0.5)]
for k, _, g, p in FMECA:
    cn, crit = PR.criticidad(g, p)
    r[f"fm_{k}_sn"] = str(PR.GRAVEDAD[g])
    r[f"fm_{k}_pn"] = str(PR.numero_probabilidad(p))
    r[f"fm_{k}_cn"] = str(cn)
    r[f"fm_{k}_crit"] = "sí" if crit else "no"
    r[f"fm_{k}_p"] = es(p, 4).rstrip("0").rstrip(",")

r["fm_antena_remota"] = str(PR.criticidad("crítica", 1e-4)[0])

# --- presupuesto de ejemplo (INVENTADO) -------------------------------
PRES = {"Plataforma comercial (EM y FM)": 60000,
        "Carga útil": 15000, "Estructura y mecanismos": 8000,
        "Estación terrena": 5000, "Ensayos ambientales": 12000,
        "Viajes, envíos y varios": 5000}
sub = sum(PRES.values())
r["pres_sub"] = con(sub, "€", 0)
r["pres_cont"] = con(0.2 * sub, "€", 0)
r["pres_total"] = con(1.2 * sub, "€", 0)
for i, (k, v) in enumerate(PRES.items(), 1):
    r[f"pres_{i}"] = con(v, "€", 0)
    r[f"pres_{i}_pc"] = pc(v / sub, 0)
r["lanz_3u"] = con(DATOS["spacex_usd_kg"] * 6, "USD", 0)

# --- ejercicios --------------------------------------------------------
ev = PR.valor_ganado(50000, 55000, 60000, 120000)
r["e4_spi"] = es(ev["spi"], 2)
r["e4_cpi"] = es(ev["cpi"], 2)
r["e4_eac"] = con(ev["eac"], "€", 0)
r["e4_sv"] = con(ev["sv"], "€", 0)
r["e4_cv"] = con(ev["cv"], "€", 0)
r["e2_pert"] = sem(PR.media_pert((6, 10, 20)), 2)
r["e6_cn1"] = str(PR.criticidad("crítica", 0.01)[0])
r["e6_cn2"] = str(PR.criticidad("mayor", 0.002)[0])
r["e6_cn3"] = str(PR.criticidad("catastrófica", 1e-6)[0])
r["e6_cn4"] = str(PR.criticidad("menor", 0.3)[0])
r["e5_perm"] = pc(PR.permanencia(0.3, 6), 0)
r["e5_perm2"] = pc(PR.permanencia(0.15, 6), 0)
tar = {"A": [], "B": ["A"], "C": ["A"], "D": ["B", "C"]}
fin, _, hol = PR.cpm(tar, {"A": 4, "B": 10, "C": 7, "D": 3})
r["e3_fin"] = sem(fin)
r["e3_holg_c"] = sem(hol["C"])
fin2, _, hol2 = PR.cpm(tar, {"A": 4, "B": 10, "C": 12, "D": 3})
r["e3_fin2"] = sem(fin2)
r["e3_holg_b2"] = sem(hol2["B"])
r["e2_tri"] = sem((6 + 10 + 20) / 3, 2)

print(json.dumps(r, ensure_ascii=False, indent=1))
