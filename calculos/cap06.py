"""Capítulo 6 — cifras de «Geometría de la misión».

Visibilidad desde la estación terrena (misiones/geometria.py y
misiones/orbita.py), ángulo beta y eclipses a lo largo de un año,
franja de la carga útil y los resultados del laboratorio
(resultados/06_pasos.json, que escribe laboratorios/06_pasos.py).
Imprime un JSON {clave: texto}. Los datos citados llevan su fuente en
DATOS.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import geometria as G  # noqa: E402
from misiones import orbita as O  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

DATOS = {
    # OpenStreetMap (Nominatim), C. Jordi Girona, Barcelona, 2026-12-10;
    # redondeado al milésimo de grado (unos 100 m)
    "upc_lat": 41.389, "upc_lon": 2.113, "upc_alt_km": 0.1,
    # USNO, «Computing Approximate Solar Coordinates»: unos 1′
    "usno_precision": "un minuto de arco",
    # Hipótesis del libro: SSO de 500 km con LTAN 10:30 y una órbita
    # como la de la Estación Espacial (51,6°, 420 km) para comparar
    "h_ref": 500.0, "ltan_ref": 10.5, "i_iss": 51.6, "h_iss": 420.0,
}


def serie_beta(i_deg, raan0_deg, jd0, draan_deg_dia, dias=365, paso=1):
    """β diaria durante un año con la regresión nodal de J₂."""
    return [G.angulo_beta(i_deg, raan0_deg + draan_deg_dia * d, jd0 + d)
            for d in range(0, dias, paso)]


def orbitas_anuales():
    """β y fracción de eclipse durante 2027 para tres órbitas."""
    jd0 = G.jd(2027, 1, 1)
    out = {}
    h = DATOS["h_ref"]
    a = O.R_T + h
    i_sso = math.degrees(O.inclinacion_heliosincrona(h))
    dr = O.grados_por_dia(O.tasas_j2(a, 0, math.radians(i_sso))[0])
    for nombre, ltan in (("sso1030", DATOS["ltan_ref"]), ("sso0600", 6.0)):
        b = serie_beta(i_sso, G.raan_para_ltan(ltan, jd0), jd0, dr)
        out[nombre] = (h, b)
    hi = DATOS["h_iss"]
    dri = O.grados_por_dia(O.tasas_j2(O.R_T + hi, 0,
                                      math.radians(DATOS["i_iss"]))[0])
    out["iss"] = (hi, serie_beta(DATOS["i_iss"], 0.0, jd0, dri))
    return out


def main():
    r = {}
    r["upc_lat"] = es(DATOS["upc_lat"], 3) + "° N"
    r["upc_lon"] = es(DATOS["upc_lon"], 3) + "° E"
    r["usno_precision"] = DATOS["usno_precision"]
    r["r_t"] = con(O.R_T, "km", 3)

    # --- visibilidad frente a la altitud ---------------------------
    for h in (400, 500, 600, 800):
        for el in (0, 10):
            k = f"{h}_{el}"
            r[f"lam_{k}"] = es(G.angulo_central(h, el), 1) + "°"
            r[f"eta_{k}"] = es(G.angulo_nadir(h, el), 1) + "°"
            r[f"rho_{k}"] = con(O.distancia_oblicua(h, el), "km", 0)
            r[f"tmax_{k}"] = con(G.duracion_paso(h, el, 90) / 60, "min", 1)
            r[f"area_{k}"] = pc(O.fraccion_area_visible(h, el), 1)
            r[f"radio_{k}"] = con(math.radians(G.angulo_central(h, el))
                                  * O.R_T, "km", 0)
    r["per_500"] = con(O.periodo(O.R_T + 500) / 60, "min", 1)
    r["n_500"] = es(math.degrees(O.movimiento_medio(O.R_T + 500)) * 60, 3) \
        + " °/min"
    # pasos no cenitales a 500 km, el_min 10°
    for em in (20, 30, 45, 60):
        r[f"dur_500_{em}"] = con(G.duracion_paso(500, 10, em) / 60, "min", 1)
        r[f"lmin_500_{em}"] = es(G.angulo_central(500, em), 2) + "°"
    r["dur_500_10_20"] = con(G.duracion_paso(500, 10, 20) / 60, "min", 1)
    r["frac_30"] = pc(G.duracion_paso(500, 10, 30)
                      / G.duracion_paso(500, 10, 90), 0)
    # rotación de la Tierra durante un paso cenital a 500 km y 41,4° N
    tp = G.duracion_paso(500, 10, 90)
    gira = math.degrees(O.OMEGA_T * tp)
    r["rot_paso_deg"] = es(gira, 2) + "°"
    r["rot_paso_km"] = con(math.radians(gira) * O.R_T
                           * math.cos(math.radians(DATOS["upc_lat"])),
                           "km", 0)
    r["diam_500_10"] = con(2 * math.radians(G.angulo_central(500, 10))
                           * O.R_T, "km", 0)
    r["i_sso_menos_90"] = es(math.degrees(O.inclinacion_heliosincrona(500))
                             - 90, 1) + "°"
    # ejercicio 5: datos en tres pasos a 9600 bit/s
    tot = sum(G.duracion_paso(500, 10, e) for e in (60, 30, 20))
    r["e5_t"] = con(tot / 60, "min", 1)
    r["e5_mb"] = con(tot * 9600 / 8 / 1e6, "MB", 2)
    # ejercicio 8: cámara de 4096 píxeles a 15 m
    a8 = 15 * 4096 / 1000
    sep8 = O.deriva_traza_km(500, O.inclinacion_heliosincrona(500))
    r["e8_ancho"] = con(a8, "km", 2)
    r["e8_eta"] = es(math.degrees(math.atan(a8 / 2 / 500)), 2) + "°"
    r["e8_dias"] = es(sep8 / a8, 1)
    eta8 = math.atan(a8 / 2 / 500)
    eps8 = math.degrees(math.acos((O.R_T + 500) / O.R_T * math.sin(eta8)))
    r["e8_rho_borde"] = con(O.distancia_oblicua(500, eps8), "km", 1)
    r["e8_pix_borde"] = con(15 * O.distancia_oblicua(500, eps8) / 500,
                            "m", 2)
    # ejemplo 6.1: distancia cenital y a 10°: pérdidas de espacio libre
    r["rho_500_90"] = con(O.distancia_oblicua(500, 90), "km", 0)
    r["dB_500"] = con(20 * math.log10(O.distancia_oblicua(500, 10)
                                      / O.distancia_oblicua(500, 90)),
                      "dB", 1)

    # --- beta y eclipse --------------------------------------------
    for h in (400, 500, 800):
        r[f"bcrit_{h}"] = es(G.beta_critico(h), 1) + "°"
    for b in (0, 30, 45, 60):
        f = G.fraccion_eclipse(500, b)
        r[f"fe_500_b{b}"] = pc(f, 1)
        r[f"te_500_b{b}"] = con(f * O.periodo(O.R_T + 500) / 60, "min", 1)
    i_sso = math.degrees(O.inclinacion_heliosincrona(500))
    r["i_sso_500"] = es(i_sso, 2) + "°"
    ann = orbitas_anuales()
    for k, (h, b) in ann.items():
        fe = [G.fraccion_eclipse(h, x) for x in b]
        r[f"bmin_{k}"] = es(min(b), 1) + "°"
        r[f"bmax_{k}"] = es(max(b), 1) + "°"
        r[f"femin_{k}"] = pc(min(fe), 1)
        r[f"femax_{k}"] = pc(max(fe), 1)
        r[f"dias_sin_ecl_{k}"] = str(sum(x == 0 for x in fe))
    dr_iss = O.grados_por_dia(O.tasas_j2(O.R_T + DATOS["h_iss"], 0,
                                         math.radians(DATOS["i_iss"]))[0])
    r["draan_iss"] = es(dr_iss, 2) + " °/día"
    r["i_iss"] = es(DATOS["i_iss"], 1) + "°"
    r["h_iss"] = con(DATOS["h_iss"], "km", 0)
    # ciclo del nodo respecto al Sol (días)
    r["ciclo_beta_iss"] = con(360 / (0.98564736 - dr_iss), "días", 0)
    # Sol el 21-12-2026: declinación
    _, dec, dist = G.sol(G.jd(2026, 12, 21, 12))
    r["dec_sol_dic"] = es(dec, 2) + "°"
    r["dist_sol_dic"] = es(dist, 4) + " UA"
    # ecuación del tiempo (USNO: EqT = q/15 − AR): Sol medio frente al
    # Sol verdadero, que explica por qué β oscila en una SSO
    eqt = []
    for d in range(365):
        j = G.jd(2027, 1, 1) + d
        q = (280.459 + 0.98564736 * (j - 2451545.0)) % 360
        x = (q - G.sol(j)[0] + 180) % 360 - 180
        eqt.append(4 * x)                      # 1° = 4 min
    r["eqt_max"] = con(max(abs(x) for x in eqt), "min", 1)

    # --- cobertura --------------------------------------------------
    for eta in (5, 10, 30, 45):
        r[f"franja_500_{eta}"] = con(G.franja(500, eta), "km", 0)
    sep = O.deriva_traza_km(500, math.radians(i_sso))
    r["sep_traza_500"] = con(sep, "km", 0)
    r["orb_dia_500"] = es(86400 / O.periodo(O.R_T + 500), 2)
    r["orb_5d_500"] = es(5 * 86400 / O.periodo(O.R_T + 500), 2)
    r["dias_cubrir_10"] = es(sep / G.franja(500, 10), 1)
    r["dias_cubrir_45"] = es(sep / G.franja(500, 45), 1)
    # cámara: 4 Mpx de 2048 píxeles, 30 m por píxel → semiángulo
    gsd, npx = 30.0, 2048
    ancho = gsd * npx / 1000
    eta = math.degrees(math.atan(ancho / 2 / 500))
    r["cam_ancho"] = con(ancho, "km", 1)
    r["cam_eta"] = es(eta, 2) + "°"
    r["cam_dias"] = es(sep / ancho, 1)

    # --- laboratorio ----------------------------------------------
    lab = json.loads((REPO / "resultados/06_pasos.json").read_text())
    r["lab_i"] = es(lab["i_deg"], 2) + "°"
    r["lab_t"] = con(lab["periodo_min"], "min", 1)
    for el in ("0", "10", "20"):
        s = lab[f"el{el}"]
        r[f"lab{el}_n"] = str(s["n"])
        r[f"lab{el}_dmin"] = str(min(s["por_dia"]))
        r[f"lab{el}_dmax"] = str(max(s["por_dia"]))
        r[f"lab{el}_min_dia"] = con(sum(s["min_por_dia"])
                                    / len(s["min_por_dia"]), "min", 1)
        r[f"lab{el}_dur_media"] = con(s["dur_media_s"] / 60, "min", 1)
        r[f"lab{el}_dur_max"] = con(s["dur_max_s"] / 60, "min", 2)
        r[f"lab{el}_n30"] = str(s["n_el30"])
    r["lab_teoria"] = con(lab["teoria_dur_max_s"] / 60, "min", 2)
    r["lab_dif"] = pc(lab["el10"]["dur_max_s"] / lab["teoria_dur_max_s"]
                      - 1, 1)
    pasos = lab["pasos"]
    r["lab_corto"] = con(min(p["duracion_s"] for p in pasos) / 60,
                         "min", 1)
    r["lab_elmax"] = es(max(p["el_max"] for p in pasos), 1) + "°"
    manana = sum(6 <= (p["aos_s"] / 3600) % 24 < 18 for p in pasos)
    r["lab_manana"] = str(manana)
    r["lab_noche"] = str(len(pasos) - manana)
    r["lab_ratio_10_20"] = es(
        sum(lab["el10"]["min_por_dia"]) / sum(lab["el20"]["min_por_dia"]), 1)
    r["lab_min_semana"] = con(sum(p["duracion_s"] for p in pasos) / 60,
                              "min", 0)
    # ejercicio 10: 20 MB/día a 9600 bit/s
    for el in ("10", "20"):
        mpd = sum(lab[f"el{el}"]["min_por_dia"]) / len(
            lab[f"el{el}"]["min_por_dia"])
        mb = mpd * 60 * 9600 / 8 / 1e6
        r[f"e10_mb_{el}"] = con(mb, "MB", 2)
        r[f"e10_margen_{el}"] = pc(mb / 20 - 1, 0)
    r["e10_min_req"] = con(20e6 * 8 / 9600 / 60, "min", 0)
    r["e10_bps_req"] = con(20e6 * 8 / (sum(lab["el10"]["min_por_dia"])
                                       / 7 * 60) / 1000, "kbit/s", 0)
    e11 = json.loads((REPO / "resultados/06_e11_horizonte.json")
                     .read_text())
    r["e11_n"] = str(e11["mascara"]["n"])
    r["e11_min"] = con(e11["mascara"]["min"], "min", 0)
    r["e11_ref_n"] = str(e11["uniforme10"]["n"])
    r["e11_ref_min"] = con(e11["uniforme10"]["min"], "min", 0)
    r["e11_perdida"] = pc(1 - e11["mascara"]["min"]
                          / e11["uniforme10"]["min"], 0)
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
