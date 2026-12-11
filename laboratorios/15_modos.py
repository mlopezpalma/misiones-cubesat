"""Laboratorio 15: la máquina de estados de modos, con software en el
bucle (SIL). Un día y medio de un 3U simulado: la máquina de
misiones.software_vuelo recibe la telemetría de un modelo sencillo
del satélite (energía, giro, antenas) y los telecomandos de los pasos
sobre la estación, y se le inyectan fallos.

Modelo (HIPÓTESIS del libro): batería de 20 Wh; células en las seis
caras del 3U girando al azar (capítulo 1) a 500 km con β = 0; cinco
pasos de 10 minutos en 36 h; giro de 10 °/s que B-dot frena con una
constante de 15 minutos; el primer intento de despliegue de antenas
falla; a las 20 h, un latch-up de 60 s en la carga útil.
Escribe resultados/15_modos.json.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import cubesat as CS  # noqa: E402
from misiones import software_vuelo as SV  # noqa: E402
from misiones.orbita import R_T, periodo  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
DT = 10.0                          # s
T_FIN = 36 * 3600.0
BAT_WH = 20.0
SOC0 = 0.8
PASOS = [(h * 3600, h * 3600 + 600) for h in (2, 8, 14, 26, 32)]
TCS = {1: "CARGA_UTIL", 3: "SALIR_SEGURO", 4: "CARGA_UTIL"}
LATCHUP = (20 * 3600, 20 * 3600 + 60)


def entorno():
    t_orb = periodo(R_T + 500.0)
    f_ecl = CS.caida_eclipse(500.0)
    _, p_luz = CS.potencia_volteo(CS.FORMATOS["3U"],
                                  CS.potencia_celula())
    return t_orb, f_ecl, p_luz


def simular(fallos=True):
    t_orb, f_ecl, p_luz = entorno()
    e = SV.Estado()
    soc, giro = SOC0, 10.0
    t_est = None
    serie = {"t_h": [], "modo": [], "soc": []}
    usados = set()
    t = 0.0
    while t <= T_FIN:
        fase = (t % t_orb) / t_orb
        luz = fase < 1 - f_ecl
        if e.modo == "ESTABILIZACION":
            t_est = t if t_est is None else t_est
            giro = 10.0 * math.exp(-(t - t_est) / 900.0)
        tm = {"soc": soc, "giro": giro,
              "antena_ok": e.intentos_despliegue >= 1,
              "sobrecorriente": fallos and LATCHUP[0] <= t < LATCHUP[1],
              "mag_ok": True}
        tc = None
        for i, (a, b) in enumerate(PASOS):
            if a <= t < b and i not in usados:
                tc = TCS.get(i, "PING")
                usados.add(i)
        SV.paso(e, t, tm, tc)
        p = (p_luz if luz else 0.0) - SV.CONSUMO_W[e.modo]
        soc = min(1.0, max(0.0, soc + p * DT / 3600 / BAT_WH))
        if int(t) % 60 == 0:
            serie["t_h"].append(t / 3600)
            serie["modo"].append(SV.MODOS.index(e.modo))
            serie["soc"].append(soc)
        t += DT
    tiempo = {m: 0.0 for m in SV.MODOS}
    for m in serie["modo"]:
        tiempo[SV.MODOS[m]] += 60 / 3600
    return {"serie": serie, "eventos": e.eventos,
            "horas_por_modo": tiempo, "soc_min": min(serie["soc"]),
            "p_luz_w": p_luz, "f_eclipse": f_ecl, "t_orbita_s": t_orb,
            "intentos_despliegue": e.intentos_despliegue,
            "bat_wh": BAT_WH, "soc0": SOC0}


def main():
    res = simular()
    (REPO / "resultados/15_modos.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    for t, de, a, motivo in res["eventos"]:
        print(f"{t / 3600:6.2f} h  {de:>14s} → {a:<14s} {motivo}")
    print(f"SoC mínimo {res['soc_min']:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
