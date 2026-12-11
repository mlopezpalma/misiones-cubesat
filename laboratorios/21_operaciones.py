"""Laboratorio 21: simulador de operaciones de un CubeSat.

Uso: python laboratorios/21_operaciones.py            (los 5 casos)
     python laboratorios/21_operaciones.py --codigo K7Q2
     python laboratorios/21_operaciones.py --codigo K7Q2 --revelar
Parte A: planificación de pasos y del volumen de datos para la órbita
SUPUESTA del capítulo 6 (SSO de 500 km, LTAN 10:30) sobre la UPC.
Parte B: telemetría SINTÉTICA de 10 días con una anomalía inyectada y
el diagnóstico del operador. Con --codigo, el escenario queda oculto
(lo elige el código que da el tutor) y la telemetría se escribe en
resultados/21_telemetria.csv para diagnosticarla. Sin --codigo,
escribe resultados/21_operaciones.json.
"""
import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import geometria as G  # noqa: E402
from misiones import operaciones as P  # noqa: E402
from misiones import orbita as O  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
DIAS = 10
LIM = {"v_amarillo": 7.8, "v_rojo": 7.0, "t_bat": 35.0, "mem": 90.0}
ENLACE = {"tasa_bps": 9600, "eficiencia": 0.7, "t_adq_s": 30.0}
GENERADO = {"hk_b_dia": 40 * 1440, "img_b": 500e3, "img_dia": 4}


def pasos(dias, h=500.0, ltan=10.5, lat=41.389, lon=2.113):
    jd0 = G.jd(2026, 12, 14) - 1 / 24
    i = O.inclinacion_heliosincrona(h)
    raan = math.radians(G.raan_para_ltan(ltan, jd0))
    elem = (O.R_T + h, 0.0, i, raan, 0.0, 0.0)
    return G.buscar_pasos(elem, jd0, dias, lat, lon, 0.1, 10.0)


def planificar(ps, dias):
    cap = [0.0] * dias
    for p in ps:
        d = min(int(p["aos_s"] // 86400), dias - 1)
        cap[d] += P.bytes_por_paso(p["duracion_s"], **ENLACE)
    gen = GENERADO["hk_b_dia"] + GENERADO["img_b"] * GENERADO["img_dia"]
    q = P.cola([gen] * dias, cap)
    return {"n_pasos": len(ps), "cap_dia_b": cap, "gen_dia_b": gen,
            "cola_b": q.tolist(),
            "min_dia": sum(p["duracion_s"] for p in ps) / 60 / dias}


def llega(t_evento, ps):
    """Primer paso que empieza después del evento: el operador no ve la
    telemetría hasta que la baja (almacenamiento y reenvío)."""
    for p in ps:
        if p["aos_s"] >= t_evento:
            return p["aos_s"]
    return math.inf


def diagnosticar(d):
    """Lo que vería un operador con las herramientas del capítulo."""
    t, dia = d["t_s"], (d["t_s"] // 86400).astype(int)
    r = {}
    for nom, x, lo, hi in (("v_amarillo", d["v_bat"], LIM["v_amarillo"],
                            np.inf),
                           ("t_bat", d["t_bat"], -np.inf, LIM["t_bat"]),
                           ("mem", d["mem_pc"], -np.inf, LIM["mem"])):
        a = P.alarmas(x, lo, hi, persistencia=3)
        r[nom] = float(t[a[0]]) if a else None
    vmin = [d["v_bat"][dia == k].min() for k in range(dia.max() + 1)]
    r["tendencia_dia"] = None
    for k in range(4, len(vmin) + 1):   # ventana: los 3 últimos días
        dias = np.arange(k - 3, k)
        a, b, eb = P.tendencia(dias, vmin[k - 3:k])
        if b + 3 * eb < 0 and b < -0.005:    # 3σ y > 5 mV/día
            r["tendencia_dia"] = k
            r["tendencia_mv_dia"] = 1e3 * b
            r["tendencia_cruce_dia"] = P.cruce(a, b, LIM["v_amarillo"])
            break
    k = P.atascado(d["t_obc"], ventana=30)
    r["atascado"] = float(t[k + 29]) if k is not None else None
    rr = P.reinicios(d["uptime_s"])
    r["reinicios"] = len(rr)
    r["primer_reinicio"] = float(t[rr[0]]) if rr else None
    r["t_bat_max"] = float(d["t_bat"].max())
    r["v_min"] = float(min(vmin))
    return r


def escribir_csv(d, ruta):
    claves = list(d)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(claves)
        for fila in zip(*(d[k] for k in claves)):
            w.writerow([f"{v:.4f}" if isinstance(v, float) else v
                        for v in fila])


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--codigo")
    ap.add_argument("--revelar", action="store_true")
    a = ap.parse_args(argv)
    if a.codigo:
        esc = P.escenario_de_codigo(a.codigo)
        sem = int.from_bytes(hashlib.sha256(a.codigo.encode())
                             .digest()[:4], "big")
        d = P.telemetria(DIAS, esc, np.random.default_rng(sem),
                         inicio_anomalia_d=1.5 + sem % 30 / 10)
        escribir_csv(d, REPO / "resultados/21_telemetria.csv")
        print("telemetría en resultados/21_telemetria.csv")
        if a.revelar:
            print(f"escenario: {esc}")
        return 0
    ps = pasos(DIAS)
    res = {"plan": planificar(ps, DIAS), "limites": LIM,
           "enlace": ENLACE, "generado": GENERADO, "sintetico": True,
           "casos": {}}
    for esc in P.ESCENARIOS:
        d = P.telemetria(DIAS, esc, np.random.default_rng(2026))
        r = diagnosticar(d)
        for k in ("v_amarillo", "t_bat", "mem", "atascado",
                  "primer_reinicio"):
            if r[k] is not None:
                r[k + "_visto"] = llega(r[k], ps)
        res["casos"][esc] = r
    (REPO / "resultados/21_operaciones.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    for esc, r in res["casos"].items():
        print(esc, {k: v for k, v in r.items() if v})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
