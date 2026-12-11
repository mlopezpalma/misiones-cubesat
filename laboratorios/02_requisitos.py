"""Laboratorio 2: revisar requisitos y cerrar presupuestos con margen.

1. Lee una lista de requisitos (CSV con ; como separador), busca
   defectos de redacción y de trazabilidad y construye la matriz de
   verificación por método: T (prueba), A (análisis), R (revisión de
   diseño) e I (inspección), los cuatro de ECSS-E-ST-10-02C Rev.1.
2. Calcula los presupuestos de masa (con MGA por madurez y el margen
   de GSFC-STD-1000 Rev. I), potencia y datos, y un Monte Carlo del
   crecimiento de masa.

Sin argumentos usa los datos INVENTADOS de datos/02_*. Escribe
resultados/02_requisitos.json.
"""
import csv
import json
import re
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from misiones import cubesat as C  # noqa: E402

METODOS = {"T": "prueba", "A": "análisis", "R": "revisión de diseño",
           "I": "inspección"}
VAGAS = ["suficiente", "adecuad", "correctamente", "lo más",
         "posible", "rápid", "aproximad", "etc", "fácil", "minimiz",
         "maximiz", "optimiz", "robust", "flexible", "y/o"]


def leer_requisitos(ruta):
    filas = [ln for ln in Path(ruta).read_text().splitlines()
             if ln.strip() and not ln.startswith("#")]
    return list(csv.DictReader(filas, delimiter=";"))


def defectos(req, ids):
    """Lista de defectos de un requisito (texto, método, padre)."""
    t, d = req["texto"].lower(), []
    if "deberá" not in t:
        d.append("no usa «deberá»")
    if t.count("deberá") > 1:
        d.append("compuesto: dos requisitos en uno")
    d += [f"vago: «{v}»" for v in VAGAS if v in t]
    if not re.search(r"\d", t):
        d.append("sin cifra que medir")
    if req["metodo"] not in METODOS:
        d.append("sin método de verificación")
    if req["nivel"] != "mision":
        if not req["padre"]:
            d.append("huérfano: sin requisito padre")
        elif req["padre"] not in ids:
            d.append(f"padre inexistente: {req['padre']}")
    return d


def revisar(reqs):
    ids = {r["id"] for r in reqs}
    malos = {r["id"]: defectos(r, ids) for r in reqs}
    matriz = {m: sorted(r["id"] for r in reqs if r["metodo"] == m)
              for m in METODOS}
    return {k: v for k, v in malos.items() if v}, matriz


def masa(p):
    """Masa básica, MGA y margen con la definición de GSFC-STD-1000
    Rev. I: (admisible − prevista)/básica, con prevista = básica + MGA.
    """
    basica = sum(m for _, m, _ in p["masa"])
    mga = sum(m * p["mga_por_madurez"][k] for _, m, k in p["masa"])
    adm = p["masa_admisible_g"]
    return {"basica_g": basica, "mga_g": mga,
            "prevista_g": basica + mga,
            "margen_g": adm - basica - mga,
            "margen": (adm - basica - mga) / basica}


def triangular_inv(u, a, c, b):
    """Inversa de la función de distribución triangular(a, c, b)."""
    fc = (c - a) / (b - a)
    return np.where(u < fc, a + np.sqrt(u * (b - a) * (c - a)),
                    b - np.sqrt((1 - u) * (b - a) * (b - c)))


def montecarlo(p, correlado=False):
    """Crecimiento de cada elemento triangular(−MGA/4, MGA/2, 2·MGA):
    hipótesis del laboratorio, no de una norma. Independientes, o
    todos con el mismo cuantil (correlación total)."""
    mc = p["montecarlo"]
    rng = np.random.default_rng(mc["semilla"])
    tot = np.zeros(mc["n"])
    u_comun = rng.random(mc["n"])
    for _, m, k in p["masa"]:
        g = p["mga_por_madurez"][k]
        u = u_comun if correlado else rng.random(mc["n"])
        tot += m * (1 + triangular_inv(u, -g / 4, g / 2, 2 * g))
    q = np.percentile(tot, [5, 50, 95])
    adm = p["masa_admisible_g"]
    return tot, {"media_g": float(tot.mean()),
                 "sigma_g": float(tot.std()),
                 "p5_g": q[0], "p50_g": q[1], "p95_g": q[2],
                 "p_exceso": float((tot > adm).mean())}


def potencia(p):
    """Generación media en la órbita (método del capítulo 1) frente
    al consumo medio Σ P·ciclo; margen = (disp. − cons.)/disp."""
    q = p["potencia"]
    f = C.FORMATOS["3U"]
    _, p_luz = C.potencia_volteo(f, C.potencia_celula())
    gen = (p_luz * (1 - C.caida_eclipse(q["altitud_km"]))
           * q["degradacion_fin_vida"] * q["rendimiento_conversion"])
    cons = sum(w * c for _, w, c in q["cargas"])
    return {"generada_w": gen, "consumida_w": cons,
            "margen": (gen - cons) / gen}


def datos(p):
    """Volumen diario que se genera frente al que cabe en los pasos."""
    d = p["datos"]
    img_mb = d["pixeles"] * d["bits_pixel"] / 8 / 1e6 / d["compresion"]
    gen = d["imagenes_dia"] * img_mb + d["telemetria_mb_dia"]
    cap = (d["pasos_dia"] * d["minutos_utiles_paso"] * 60
           * d["tasa_bajada_bit_s"] * d["eficiencia_protocolo"] / 8e6)
    return {"imagen_mb": img_mb, "generado_mb": gen,
            "capacidad_mb": cap,
            "margen": (cap - gen) / cap}


def main(argv):
    rq = argv[0] if argv else REPO / "datos/02_requisitos_ejemplo.csv"
    pr = (argv[1] if len(argv) > 1
          else REPO / "datos/02_presupuestos_ejemplo.json")
    reqs = leer_requisitos(rq)
    malos, matriz = revisar(reqs)
    p = json.loads(Path(pr).read_text())
    tot, mc = montecarlo(p)
    tot_c, mc_c = montecarlo(p, correlado=True)
    bordes = np.linspace(min(tot.min(), tot_c.min()),
                         max(tot.max(), tot_c.max()), 61)
    hist = np.histogram(tot, bins=bordes)[0]
    hist_c = np.histogram(tot_c, bins=bordes)[0]
    sal = {"n_requisitos": len(reqs), "defectos": malos,
           "matriz": matriz, "masa": masa(p), "montecarlo": mc,
           "montecarlo_correlado": mc_c,
           "histograma": {"cuentas": hist.tolist(),
                          "cuentas_correlado": hist_c.tolist(),
                          "bordes_g": bordes.tolist()},
           "potencia": potencia(p), "datos": datos(p)}
    out = REPO / "resultados" / "02_requisitos.json"
    out.write_text(json.dumps(sal, indent=1, ensure_ascii=False))
    print(f"{len(malos)} de {len(reqs)} requisitos con defectos")
    for k, v in malos.items():
        print(f"  {k}: {'; '.join(v)}")
    for k in ("masa", "potencia", "datos"):
        print(f"margen de {k}: {100 * sal[k]['margen']:.1f} %")
    print(f"P(masa > admisible): {mc['p_exceso']:.3f} independientes,"
          f" {mc_c['p_exceso']:.3f} correlados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
