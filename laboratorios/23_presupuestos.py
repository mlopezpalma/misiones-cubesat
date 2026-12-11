"""Laboratorio 23: el cuaderno de presupuestos de tu misión.

Uso: python laboratorios/23_presupuestos.py [mision.json]
Sin argumento usa datos/23_mision_ejemplo.json (misión EJ-1, datos
INVENTADOS). Calcula los presupuestos de masa, potencia, energía,
datos, enlace, memoria y vida orbital con sus márgenes, y el
semáforo de cada uno frente a la política de márgenes de la ESA
para CubeSats IOD (2016) o a las hipótesis del libro. Escribe
resultados/23_presupuestos.json.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import atmosfera as AT  # noqa: E402
from misiones import cubesat as C  # noqa: E402
from misiones import geometria as G  # noqa: E402
from misiones import operaciones as OP  # noqa: E402
from misiones import orbita as O  # noqa: E402
from misiones import presupuestos as PR  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
REQ_DATOS = 0.20      # margen de datos: hipótesis del libro


def geometria(m):
    h, ltan = m["orbita"]["h_km"], m["orbita"]["ltan_h"]
    jd0 = G.jd(2027, 1, 1)
    i = math.degrees(O.inclinacion_heliosincrona(h))
    raan0 = G.raan_para_ltan(ltan, jd0)
    betas = [G.angulo_beta(i, (raan0 + 0.9856 * d) % 360, jd0 + d)
             for d in range(0, 365, 5)]
    b_peor = min(betas, key=abs)           # el eclipse más largo
    elem = (O.R_T + h, 0.0, math.radians(i), math.radians(
        G.raan_para_ltan(ltan, G.jd(2026, 12, 14) - 1 / 24)), 0.0, 0.0)
    e = m["estacion"]
    ps = G.buscar_pasos(elem, G.jd(2026, 12, 14) - 1 / 24, 7, e["lat"],
                        e["lon"], e["alt_km"], e["el_min"])
    return {"i_deg": i, "beta_min": min(betas), "beta_max": max(betas),
            "beta_peor": b_peor,
            "f_eclipse": G.fraccion_eclipse(h, b_peor),
            "f_eclipse_b0": G.fraccion_eclipse(h, 0.0),
            "periodo_s": O.periodo(O.R_T + h), "pasos": ps}


def presupuestos(m):
    g = geometria(m)
    f = C.FORMATOS[m["formato"]]
    r = {"geometria": {k: v for k, v in g.items() if k != "pasos"}}
    # masa
    nom, mad = PR.con_madurez(m["masa"])
    r["masa"] = {"nominal": nom, "madurez": mad,
                 "limite": f.masa_max_kg,
                 "margen": PR.margen_disponible(f.masa_max_kg, mad),
                 "requerido": PR.MARGEN_SISTEMA}
    # potencia: el transmisor solo emite en los pasos
    min_dia = sum(p["duracion_s"] for p in g["pasos"]) / 60 / 7
    cargas = [(n, w, (min_dia / 1440 if c == "pasos" else c), mm)
              for n, w, c, mm in m["cargas"]]
    pnom, pmad = PR.potencia_media(cargas)
    # cuatro caras largas que giran frente al Sol: área media 4/π
    # caras, por cos β (el peor β para la luz es el mayor |β|)
    pa = m["paneles"]
    n_cara = C.celulas_en_cara(100.0, f.z_mm)
    n_cel = n_cara * pa["caras_con_celulas"]
    b_luz = max(abs(g["beta_min"]), abs(g["beta_max"]))
    p_sol = (n_cara * C.potencia_celula() * 4 / math.pi
             * math.cos(math.radians(b_luz))
             * pa["degradacion_fin_vida"] * pa["rend_mppt"])
    p_med = PR.generacion_media(p_sol, g["f_eclipse"])
    r["potencia"] = {"consumo_nominal": pnom, "consumo_madurez": pmad,
                     "n_celulas": n_cel, "p_sol": p_sol,
                     "beta_luz": b_luz,
                     "generacion": p_med,
                     "margen": PR.margen_disponible(p_med, pmad),
                     "requerido": PR.MARGEN_SISTEMA, "tx_ciclo":
                     min_dia / 1440}
    # energía: el eclipse más largo con el consumo con madurez
    t_ecl = g["f_eclipse"] * g["periodo_s"]
    dod = PR.profundidad_descarga(pmad, t_ecl,
                                  m["bateria"]["capacidad_wh"])
    r["bateria"] = {"t_eclipse_s": t_ecl, "dod": dod,
                    "dod_max": m["bateria"]["dod_max"],
                    "margen": m["bateria"]["dod_max"] / dod - 1,
                    "requerido": 0.0}
    # datos
    en, da = m["enlace"], m["datos"]
    cap = sum(OP.bytes_por_paso(p["duracion_s"], en["tasa_bps"],
                                en["eficiencia"], en["t_adq_s"])
              for p in g["pasos"]) / 7
    gen = da["hk_b_dia"] + da["img_b"] * da["img_dia"]
    r["datos"] = {"generado": gen, "capacidad": cap,
                  "margen": PR.margen_disponible(cap, gen),
                  "requerido": REQ_DATOS, "min_dia": min_dia,
                  "pasos_dia": len(g["pasos"]) / 7}
    # enlace a la elevación mínima
    d = O.distancia_oblicua(m["orbita"]["h_km"],
                            m["estacion"]["el_min"])
    e = PR.enlace(en["p_tx_w"], en["g_tx_db"], en["g_rx_db"], d,
                  en["f_hz"], en["t_sis_k"], en["tasa_bps"],
                  en["perdidas_db"], en["eb_n0_req_db"])
    r["enlace"] = {**e, "d_km": d, "requerido": en["margen_req_db"]}
    # memoria y procesador
    me = m["memoria"]
    r["memoria"] = {"margen": PR.margen_disponible(me["ram_kb"],
                                                   me["ram_usada_kb"]),
                    "requerido": 0.5, "cpu_pico": me["cpu_pico"]}
    # vida orbital: área media de Cauchy del cuerpo y de los paneles
    vi = m["vida"]
    # una placa fina de área A tiene un área media proyectada A/2
    area = f.superficie_m2 / 4 + 2 * vi["area_panel_m2"] / 2
    b = AT.coef_balistico(mad, area, vi["cd"])
    vidas = {k: AT.vida_orbital(m["orbita"]["h_km"], b, k)
             for k in AT.ESCENARIOS}
    r["vida"] = {"area_media": area, "b": b, "anios": vidas,
                 "plazo": vi["plazo_anios"]}
    for k in ("masa", "potencia", "bateria", "datos", "memoria"):
        r[k]["veredicto"] = PR.semaforo(r[k]["margen"],
                                        r[k]["requerido"])
    r["enlace"]["veredicto"] = PR.semaforo(e["margen_db"],
                                           en["margen_req_db"])
    return r


def main(argv):
    ejemplo = REPO / "datos/23_mision_ejemplo.json"
    ruta = Path(argv[0]) if argv else ejemplo
    m = json.loads(Path(ruta).read_text())
    r = presupuestos(m)
    r["mision"] = m["nombre"]
    r["inventado"] = ruta.name == "23_mision_ejemplo.json"
    (REPO / "resultados/23_presupuestos.json").write_text(
        json.dumps(r, indent=1, ensure_ascii=False))
    for k in ("masa", "potencia", "bateria", "datos", "enlace",
              "memoria"):
        x = r[k]
        mg = x.get("margen", x.get("margen_db"))
        print(f"{k:9s} margen {mg:7.2f} (pide {x['requerido']}) "
              f"→ {x['veredicto']}")
    print("vida (años):", {k: round(v, 1)
                           for k, v in r["vida"]["anios"].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
