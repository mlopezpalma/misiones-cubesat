"""Laboratorio 19: presupuesto de Δv y elección del propulsor.

Uso: python laboratorios/19_presupuesto_dv.py
Un 3U de 4 kg (HIPÓTESIS del libro) que debe mantener 450 km durante
3 años, hacer maniobras de evasión y desorbitarse al final para
reentrar en menos de 5 años. Suma el Δv con un margen, y calcula la
masa de propulsante, su volumen y el tiempo de maniobra con tres
tecnologías de impulso específico típico (hipótesis dentro de los
rangos de la NASA, SST-SoA 2026). Escribe
resultados/19_presupuesto_dv.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import atmosfera as A  # noqa: E402
from misiones import cubesat as C  # noqa: E402
from misiones import propulsion as P  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
MASA = 4.0                         # kg
AREA = C.FORMATOS["3U"].superficie_m2 / 4     # Cauchy: gira al azar
H, ANIOS, PLAZO = 450.0, 3.0, 5.0
N_EVASION, DV_EVASION = 4, 1.0     # maniobras y m/s por maniobra
MARGEN = 0.25                      # 25 % sobre el total

TECNOLOGIAS = {   # Isp (s), densidad (kg/L) y η: HIPÓTESIS del libro
    "gas frío N₂": {"isp": round(P.isp_ideal(1.4, 0.0280134, 293.0,
                                              0.01), 1),
                    "rho": None, "eta": None},
    "monopropulsante verde": {"isp": 231.0, "rho": 1.46, "eta": None},
    "electrospray": {"isp": 1500.0, "rho": 1.5, "eta": 0.4},
}
P_ELEC_W = 10.0                    # potencia para el propulsor
P_TANQUE = 200e5                   # Pa: nitrógeno a 200 bar


def presupuesto(escenario):
    b = A.coef_balistico(MASA, AREA)
    mant = P.dv_arrastre_anual(H, b, escenario) * ANIOS
    h_fin = A.altitud_max(PLAZO, b, escenario)
    desorb = (P.dv_hohmann(H, h_fin) if h_fin < H else 0.0)
    evas = N_EVASION * DV_EVASION
    total = (mant + desorb + evas) * (1 + MARGEN)
    return {"b": b, "mantenimiento": mant, "h_desorbitado": h_fin,
            "desorbitado": desorb, "evasion": evas, "total": total}


def propulsores(dv):
    filas = {}
    for nombre, t in TECNOLOGIAS.items():
        m = P.masa_propulsante(dv, t["isp"], MASA)
        f = {"isp": t["isp"], "masa_kg": m}
        if t["rho"] is None:          # gas a presión: tanque
            f["vol_l"] = m / P.masa_gas(P_TANQUE, 1e-3, 0.0280134,
                                        293.0)
        else:
            f["vol_l"] = m / t["rho"]
        if t["eta"]:
            fz = P.empuje_electrico(P_ELEC_W, t["isp"], t["eta"])
            f["empuje_mn"] = fz * 1e3
            f["horas"] = P.tiempo_maniobra(dv, MASA, fz) / 3600
        filas[nombre] = f
    return filas


def main():
    res = {"masa": MASA, "area": AREA, "h": H, "anios": ANIOS,
           "plazo": PLAZO, "margen": MARGEN, "p_elec": P_ELEC_W,
           "escenarios": {}}
    for esc in ("bajo", "medio", "alto"):
        pr = presupuesto(esc)
        pr["propulsores"] = propulsores(pr["total"])
        res["escenarios"][esc] = pr
        print(f"{esc:5s}: Δv total {pr['total']:6.1f} m/s "
              f"(mantenimiento {pr['mantenimiento']:.1f}, desorbitado "
              f"{pr['desorbitado']:.1f} hasta {pr['h_desorbitado']:.0f}"
              " km)")
        for n, f in pr["propulsores"].items():
            print(f"   {n:22s} {f['masa_kg'] * 1e3:7.1f} g  "
                  f"{f['vol_l']:6.3f} L")
    (REPO / "resultados/19_presupuesto_dv.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
