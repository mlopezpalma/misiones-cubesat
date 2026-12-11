"""Laboratorio 10: simulador del balance de energía órbita a órbita,
con eclipses y modos de operación.

Satélite de ejemplo (todos los consumos son HIPÓTESIS inventadas para
el ejercicio, no de equipos reales): un 3U a 500 km con dos paneles
desplegables y células AZUR 3G30-Advanced (6x12) en las cuatro caras
largas (2 por cara) y en una cara de cada panel (2 por panel), con
una batería 2S1P de celdas LG MJ1.
Escribe resultados/10_balance_energia.json.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import energia as P  # noqa: E402
from misiones.geometria import fraccion_eclipse  # noqa: E402
from misiones.orbita import R_T, periodo  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
H_KM = 500.0
T_CEL = 60.0          # °C, temperatura de las células al sol (cap. 11)
FLUENCIA_FIN = 5e14   # e/cm² de 1 MeV: fin de vida supuesto
PERDIDAS = 0.90       # cableado, sombras y desajuste: hipótesis
N_APUNTADO = 6        # una cara del cuerpo y los dos paneles, al Sol
N_TOTAL = 12          # 8 en el cuerpo y 4 en los paneles
BATERIA = P.Bateria(s=2, p=1)   # 2S1P

# Consumos de la carga en W (hipótesis del ejemplo)
P_SEGURO = 1.5        # ordenador, receptor y EPS
P_NOMINAL = 3.5       # más el control de actitud
P_CAMARA = 8.0        # carga útil encendida
P_TX = 8.0            # transmisor de bajada encendido
T_CAMARA = 10 * 60    # s por órbita de imagen
T_TX = 8 * 60         # s por paso sobre la estación


def p_celula(t_c=T_CEL, fluencia=0.0):
    """Pmp de una célula (W) a S = 1361 W/m² (escala desde 1367)."""
    pc = P.celula(t_c, fluencia)
    return pc.pmp * 1360.8 / P.S_HOJA


def generacion(apuntado=True, t_c=T_CEL, fluencia=FLUENCIA_FIN):
    """Potencia al sol de todo el generador, en W."""
    n = N_APUNTADO if apuntado else N_TOTAL / 4    # Cauchy: n/4
    return n * p_celula(t_c, fluencia) * PERDIDAS


def plan(nombre):
    """Devuelve la función consumo(k, u, sombra) de un plan de
    operaciones: qué modos se encienden en cada órbita."""
    t_orb = periodo(R_T + H_KM)
    du_cam = 2 * math.pi * T_CAMARA / t_orb
    du_tx = 2 * math.pi * T_TX / t_orb
    pasos = {4, 5, 10, 11}        # órbitas con paso sobre la estación

    def consumo(k, u, sombra):
        if nombre == "seguro":
            return P_SEGURO
        p = P_NOMINAL
        imagen = nombre in ("exigente", "nocturno") or k % 3 == 0
        centro = math.pi if nombre == "nocturno" else 0.0
        if imagen and abs(u - centro) < du_cam / 2:
            p += P_CAMARA      # al mediodía orbital, o a medianoche
        tx = nombre in ("exigente", "nocturno") or k in pasos
        if tx and abs(u - math.pi) < du_tx / 2:   # pasos en sombra
            p += P_TX
        return p
    return consumo


def correr(nombre, apuntado=True, beta=0.0, n_orb=15, fluencia=None):
    flu = FLUENCIA_FIN if fluencia is None else fluencia
    mis = P.Mision(h_km=H_KM, beta_deg=beta, bateria=BATERIA,
                   p_luz_w=generacion(apuntado, fluencia=flu))
    t, soc, car, gen = P.simular(mis, plan(nombre), n_orb)
    t_orb = periodo(R_T + H_KM)
    e_car = float(car.sum() * 30.0 / 3600)
    e_gen = float(gen.sum() * 30.0 / 3600)
    return {"plan": nombre, "apuntado": apuntado, "beta": beta,
            "p_luz": mis.p_luz_w, "soc_min": float(soc.min()),
            "soc_fin": float(soc[-1]), "dod_max": float(1 - soc.min()),
            "e_carga_wh": e_car, "e_gen_wh": e_gen,
            "p_media_carga": e_car * 3600 / (n_orb * t_orb),
            "t_h": (t / 3600).tolist()[::4], "soc": soc.tolist()[::4]}


def mppt_frente_det():
    """Potencia de 2 cadenas de 3 células en serie con MPPT (×0,90)
    y conectadas a la batería directamente, a varias temperaturas."""
    out = {}
    for t_c in (-20.0, 28.0, 60.0, 90.0):
        d = P.ajustar_diodo(P.celula(t_c))
        mpp = 6 * d.mpp()[2]
        det = {vb: P.potencia_directa(d, 3, vb) * 2
               for vb in (6.0, 6.5, 7.0, 7.4, 7.8, 8.2)}
        out[t_c] = {"mpp_w": mpp, "mppt_w": 0.9 * mpp, "det_w": det,
                    "vmp_cadena": 3 * d.mpp()[0]}
    return out


def main():
    bat = BATERIA
    res = {
        "h_km": H_KM, "t_orb_min": periodo(R_T + H_KM) / 60,
        "f_eclipse_b0": fraccion_eclipse(H_KM, 0.0),
        "bateria_wh": bat.energia_wh, "bateria_kg": bat.masa,
        "p_cel_bol_28": p_celula(28.0, 0.0),
        "p_cel_bol_60": p_celula(60.0, 0.0),
        "p_cel_fin_60": p_celula(60.0, FLUENCIA_FIN),
        "gen_apuntado": generacion(True),
        "gen_giro": generacion(False),
        "escenarios": [correr("nominal"), correr("exigente"),
                       correr("nocturno"),
                       correr("nominal", apuntado=False),
                       correr("seguro", apuntado=False),
                       correr("nominal", beta=60.0)],
        "mppt": mppt_frente_det(),
    }
    (REPO / "resultados/10_balance_energia.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    print(f"generación apuntado {res['gen_apuntado']:.2f} W; "
          f"girando {res['gen_giro']:.2f} W")
    for e in res["escenarios"]:
        print(f"{e['plan']:9s} apunt={e['apuntado']!s:5s} "
              f"β={e['beta']:4.0f}  SOCmín {e['soc_min']:.3f}  "
              f"SOCfin {e['soc_fin']:.3f}  "
              f"carga {e['p_media_carga']:.2f} W")
    return 0


if __name__ == "__main__":
    sys.exit(main())
