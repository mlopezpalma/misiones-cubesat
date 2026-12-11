"""Capítulo 18 — cifras de «Cargas útiles».

Cámara de observación de la Tierra (misiones/carga_util.py y
resultados/18_camara.json), datos frente al enlace del capítulo 16
(resultados/16_balance.json) y recepción de AIS y ADS-B. Imprime un
JSON {clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import carga_util as C  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

DATOS = {
    # ESA, Φ-sat-1 «Facts and figures» y nota de lanzamiento
    "phisat_lanz": "3 de septiembre de 2020", "phisat_h": "540 km",
    # CCSDS, libros azules (ccsds.org, consultado el 2026-12-10)
    "ccsds_121": "121.0-B-3", "ccsds_121_f": "agosto de 2020",
    "ccsds_122": "122.0-B-2", "ccsds_122_f": "septiembre de 2017",
    "ccsds_123": "123.0-B-2", "ccsds_123_f": "febrero de 2019",
    # Rec. ITU-R M.1371 (-2 leída; vigente -6, 02/2026)
    "ais_f": "161,975 y 162,025 MHz", "ais_rb": "9600 bit/s",
    "ais_ranuras": "2250", "ais_bits": "256",
    "ais_m1371": "M.1371-6", "ais_m1371_f": "febrero de 2026",
    # Informe ITU-R M.2413-0 (2017)
    "adsb_banda": "1087,7–1092,3 MHz", "adsb_us": "120 µs",
}
r = dict(DATOS)

# --- física de la cámara ------------------------------------------------
L = json.loads((REPO / "resultados/18_camara.json").read_text())
m, d = L["mision"], L["detector"]
op = {o["d_mm"]: o for o in L["opciones"]}
r["h"] = con(m["h_km"], "km", 0)
r["gsd_obj"] = con(m["gsd_m"], "m", 0)
r["pixel"] = con(d["pixel_um"], "µm", 0)
r["focal"] = con(L["focal_mm"], "mm", 0)
r["franja"] = con(L["franja_km"], "km", 1)
r["v_suelo"] = con(L["v_suelo"] / 1e3, "km/s", 2)
r["t_int"] = con(L["t_int_s"] * 1e3, "ms", 2)
for a in (50.0, 70.0, 90.0):
    k = int(a)
    o = op[a]
    r[f"fn_{k}"] = "F/" + es(o["f_num"], 1)
    r[f"airy_{k}"] = con(o["airy_m"], "m", 1)
    r[f"q_{k}"] = es(o["q"], 2)
    r[f"tajuste_{k}"] = con(o["t_ajuste_s"] * 1e3, "ms", 2)
    for rho in ("0.05", "0.3", "0.6"):
        kk = rho.replace("0.", "")
        r[f"ne_{k}_{kk}"] = es(o["electrones"][rho], 0)
        r[f"snr_{k}_{kk}"] = es(o["snr"][rho], 0)
        r[f"snraj_{k}_{kk}"] = es(o["snr_ajuste"][rho], 0)
r["pozo"] = es(d["pozo_e"], 0)
r["lectura"] = es(d["lectura_e"], 0)
r["airy_rad_50"] = es(1.22 * 0.65e-6 / 0.05 * 1e6, 1) + " µrad"
r["ifov"] = es(d["pixel_um"] / L["focal_mm"] * 1e3, 1) + " µrad"
r["airy_px_90"] = es(op[90.0]["airy_m"] / m["gsd_m"], 2)
# irradiancia en la banda y radiancia de una escena
e_banda = C.irradiancia_banda(*m["banda_um"])
r["e_banda"] = con(e_banda, "W/m²", 0)
r["e_banda_frac"] = pc(e_banda / 1360.8, 0)
rad = m["tau_atm"] ** 2 * 0.3 * e_banda * math.cos(
    math.radians(m["zenit_sol"])) / math.pi
r["rad_03"] = con(rad, "W/(m²·sr)", 1)
r["t_sol"] = con(C.T_SOL, "K", 0)
r["fot_banda"] = es(C.fotones_banda(*m["banda_um"]) / 1e21, 2) \
    + "·10²¹ fotones/(s·m²)"
# datos
r["mb_img"] = con(L["mb_imagen"], "MB", 2)
r["mb_img_bruto"] = con(L["mb_imagen"] * L["compresion"], "MB", 2)
r["n_img"] = str(L["imagenes_dia"])
r["compresion"] = es(L["compresion"], 0)
r["mb_dia"] = con(L["mb_dia"], "MB", 0)
r["mb_paso_s"] = con(L["mb_paso_s"], "MB", 0)
r["pasos_dia"] = es(L["mb_dia"] / L["mb_paso_s"], 1)
area_img = L["franja_km"] ** 2
r["area_img"] = con(area_img, "km²", 0)
r["area_dia"] = es(L["imagenes_dia"] * area_img, 0) + " km²"
# IA a bordo: hipótesis de nubosidad
NUBES = 0.6
r["nubes"] = pc(NUBES, 0)
r["mb_dia_ia"] = con(L["mb_dia"] * (1 - NUBES), "MB", 0)
FN = 0.05
r["ia_fn"] = pc(FN, 0)
r["ia_perdidas"] = es(L["imagenes_dia"] * (1 - NUBES) * FN, 1)

# --- AIS y ADS-B ------------------------------------------------------------
H = m["h_km"]
r["huella_r"] = con(C.radio_huella(H), "km", 0)
r["huella_a"] = es(C.area_huella(H) / 1e6, 1) + " millones de km²"
r["huella_r5"] = con(C.radio_huella(H, 5), "km", 0)
tau_ais = 256 / 9600
r["ais_ms"] = con(tau_ais * 1e3, "ms", 1)
for n in (100, 1000, 3000):
    p10 = C.aloha_exito(n, tau_ais, 10.0)
    r[f"ais_p10_{n}"] = pc(p10, 0 if p10 > 0.1 else 2) if p10 > 1e-4 \
        else "menos del 0,01 %"
    r[f"ais_p180_{n}"] = pc(C.aloha_exito(n, tau_ais, 180.0), 0)
    r[f"ais_g10_{n}"] = es(n * tau_ais / 10.0, 2)
p1000 = C.aloha_exito(1000, tau_ais, 10.0)
r["ais_det_1000"] = pc(C.deteccion_en_paso(p1000, 600, 10.0), 1)
p3000 = C.aloha_exito(3000, tau_ais, 10.0)
r["ais_det_3000"] = pc(C.deteccion_en_paso(p3000, 600, 10.0), 4)
r["aloha_max"] = pc(1 / (2 * math.e), 1)
r["adsb_p_1000"] = pc(C.aloha_exito(1000, 120e-6, 0.5), 0)

# --- ejemplos y ejercicios ------------------------------------------------
# ejercicio 1: GSD a 400 y 600 km con la misma cámara
for h in (400, 600):
    r[f"e1_gsd_{h}"] = con(C.gsd(h, d["pixel_um"], L["focal_mm"]), "m", 1)
    r[f"e1_franja_{h}"] = con(C.franja(h, d["n_x"], d["pixel_um"],
                                       L["focal_mm"]), "km", 1)
# ejercicio 2: cámara de 3 m a 500 km con píxel de 3,45 µm
r["e2_f"] = con(C.focal_para(500, 3.45, 3.0), "mm", 0)
d_min = 1.22 * 0.65e-6 * 500e3 / 3.0 * 1e3
r["e2_dmin"] = con(d_min, "mm", 0)
# ejercicio 5: tiempo de integración a 3 m y a 30 m
r["e5_t3"] = con(C.t_integracion_max(500, 3.0) * 1e3, "ms", 2)
r["e5_t30"] = con(C.t_integracion_max(500, 30.0) * 1e3, "ms", 1)
# ejercicio 6: SNR con ruido de lectura dominante
for n_e in (100, 1000, 10000):
    r[f"e6_snr_{n_e}"] = es(C.snr(n_e, d["lectura_e"]), 1)
r["e6_snr_poisson_10000"] = es(math.sqrt(10000), 0)
# ejercicio 7: imagen multiespectral de 4 bandas
bits4 = C.bits_imagen(d["n_x"], d["n_y"], d["bits"], 4, L["compresion"])
r["e7_mb"] = con(bits4 / 8e6, "MB", 1)
r["e7_imgs_paso"] = es(math.floor(L["mb_paso_s"] / (bits4 / 8e6)), 0)
# ejercicio 9: barcos a 3 min
r["e9_p180_3000"] = pc(C.aloha_exito(3000, tau_ais, 180.0), 0)
p = C.aloha_exito(3000, tau_ais, 180.0)
r["e9_det"] = pc(C.deteccion_en_paso(p, 600, 180.0), 0)

# --- más claves de ejercicios -------------------------------------------
r["e5_px"] = es(10e-3 / C.t_integracion_max(500, 3.0), 0)
r["e6_cruce"] = es(d["lectura_e"] ** 2, 0)
r["e13_dmin"] = con(1.22 * 0.65e-6 * 500e3 / 1.0 * 100, "cm", 0)
r["e9_g"] = es(3000 * tau_ais / 180.0, 2)
S = json.loads((REPO / "resultados/18_e11_sol.json").read_text())
for z, v in S.items():
    r[f"e11_t_{z}"] = con(v["t_ajuste_s"] * 1e3, "ms", 2)
    r[f"e11_snr_{z}"] = es(v["snr_agua"], 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
