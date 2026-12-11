"""Laboratorio 6: calendario de pasos de un CubeSat sobre la estación
terrena de tu universidad durante una semana.

Uso: python laboratorios/06_pasos.py [--h 500] [--ltan 10.5]
       [--lat 41.389] [--lon 2.113] [--alt 0.1] [--el 10]
       [--inicio 2026-12-14] [--dias 7] [--utc 1]
Por defecto: órbita SUPUESTA heliosíncrona circular de 500 km con el
nodo ascendente a las 10:30 de hora local media, y la estación en el
Campus Nord de la UPC (Barcelona; coordenadas aproximadas de
OpenStreetMap). Escribe resultados/06_pasos.json.
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import geometria as G  # noqa: E402
from misiones import orbita as O  # noqa: E402

REPO = Path(__file__).resolve().parents[1]


def orbita_sso(h_km, ltan_h, jd0):
    """Elementos (a, e, i, Ω, ω, M0) de una SSO circular con su LTAN."""
    i = O.inclinacion_heliosincrona(h_km)
    raan = math.radians(G.raan_para_ltan(ltan_h, jd0))
    return (O.R_T + h_km, 0.0, i, raan, 0.0, 0.0)


def resumir(pasos, dias):
    """Pasos por día, minutos por día y estadística de duración."""
    por_dia = [0] * dias
    min_dia = [0.0] * dias
    for p in pasos:
        d = min(int(p["aos_s"] // 86400), dias - 1)
        por_dia[d] += 1
        min_dia[d] += p["duracion_s"] / 60
    dur = [p["duracion_s"] for p in pasos] or [0.0]
    return {"n": len(pasos), "por_dia": por_dia,
            "min_por_dia": [round(m, 2) for m in min_dia],
            "dur_media_s": sum(dur) / len(dur), "dur_max_s": max(dur),
            "n_el30": sum(p["el_max"] >= 30 for p in pasos)}


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--h", type=float, default=500.0)
    ap.add_argument("--ltan", type=float, default=10.5)
    ap.add_argument("--lat", type=float, default=41.389)
    ap.add_argument("--lon", type=float, default=2.113)
    ap.add_argument("--alt", type=float, default=0.1)
    ap.add_argument("--el", type=float, default=10.0)
    ap.add_argument("--inicio", default="2026-12-14")
    ap.add_argument("--dias", type=int, default=7)
    ap.add_argument("--utc", type=float, default=1.0)  # CET = UTC+1
    a = ap.parse_args(argv)
    an, mes, dia = (int(x) for x in a.inicio.split("-"))
    jd0 = G.jd(an, mes, dia) - a.utc / 24   # 00:00 hora local
    elem = orbita_sso(a.h, a.ltan, jd0)
    res = {"hipotesis": vars(a), "i_deg": math.degrees(elem[2]),
           "periodo_min": O.periodo(elem[0]) / 60}
    for el in sorted({0.0, a.el, 20.0}):
        pasos = G.buscar_pasos(elem, jd0, a.dias, a.lat, a.lon,
                               a.alt, el)
        res[f"el{el:g}"] = resumir(pasos, a.dias)
        if el == a.el:
            res["pasos"] = pasos
    res["teoria_dur_max_s"] = G.duracion_paso(a.h, a.el, 90.0)
    salida = REPO / "resultados/06_pasos.json"
    salida.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    r = res[f"el{a.el:g}"]
    print(f"{r['n']} pasos con elevación ≥ {a.el:g}° en {a.dias} días")
    for p in res["pasos"]:
        h = p["aos_s"] / 3600
        print(f"  día {int(h // 24) + 1}  {int(h % 24):02d}:"
              f"{int(h * 60 % 60):02d}  {p['duracion_s'] / 60:4.1f} min"
              f"  elev. máx. {p['el_max']:4.1f}°")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
