"""Laboratorio 11: modelo térmico de uno y de N nodos de un 3U, caso
caliente y caso frío, con el calentador de la batería.

Satélite de ejemplo: el 3U del laboratorio 10, orientado al nadir con
el eje largo en la dirección del movimiento, sin contar los paneles
desplegables (se suponen aislados por las bisagras). Entorno de
Anderson et al. (2001) y acabados de Henninger (1984). Las masas,
calores específicos, conductancias internas y consumos son HIPÓTESIS
del ejemplo: cámbialos por los de tu diseño.
Escribe resultados/11_modelo_termico.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import termico as T  # noqa: E402
from misiones.estructura import AL6061  # noqa: E402
from misiones.energia import AREA_CELULA_M2  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
LX, LY, LZ = 0.3405, 0.100, 0.100       # avance, normal, cénit (m)
ESPESOR = 1.5e-3                        # paredes de Al 6061 (hipótesis)
ACABADO = "Anodizado negro"            # fuera de las células
CASOS = {   # β (°), disipación interna (W): hipótesis del ejemplo
    "caliente": {"beta": 75.0, "q_elec": 5.0},
    "frio": {"beta": 0.0, "q_elec": 1.5},
}
CALENTADOR = {"nodo": "bateria", "p": 1.0, "t_on_c": 3.0,
              "t_off_c": 7.0}


def caras(acabado="Anodizado negro", n_cel=2):
    """Las seis caras: nombre, normal, área y (α, ε) efectivos."""
    a_s, e_s = T.ACABADOS[acabado]
    larga, punta = LX * LY, LY * LZ
    f = n_cel * AREA_CELULA_M2 / larga       # fracción con células
    a_l = f * T.ALFA_CELULA + (1 - f) * a_s
    e_l = f * T.EPS_CELULA + (1 - f) * e_s
    return [("cenit", (0, 0, 1), larga, a_l, e_l),
            ("nadir", (0, 0, -1), larga, a_l, e_l),
            ("lado+", (0, 1, 0), larga, a_l, e_l),
            ("lado-", (0, -1, 0), larga, a_l, e_l),
            ("anterior", (1, 0, 0), punta, a_s, e_s),
            ("posterior", (-1, 0, 0), punta, a_s, e_s)]


def modelo(caso="frio", acabado="Anodizado negro", calentador=True,
           q_elec=None, beta=None, g_bat=0.02):
    c = CASOS[caso]
    nodos = []
    for nom, nrm, area, al, ep in caras(acabado):
        m = AL6061.rho * ESPESOR * area
        nodos.append(T.Nodo(nom, m * AL6061.cp, area, nrm, al, ep))
    q = c["q_elec"] if q_elec is None else q_elec
    nodos.append(T.Nodo("electronica", 0.6 * 900.0, q_int=q))
    nodos.append(T.Nodo("bateria", 0.15 * 1000.0))
    # conducción por las aristas: k·(espesor·largo)/distancia
    k = AL6061.k
    largas = ["cenit", "lado+", "nadir", "lado-"]
    cond = {}
    for i, a in enumerate(largas):
        b = largas[(i + 1) % 4]
        cond[(a, b)] = T.g_conduccion(k, ESPESOR * LX, 0.05)
        for p in ("anterior", "posterior"):
            cond[(a, p)] = T.g_conduccion(k, ESPESOR * LY, 0.12)
    cond[("electronica", "anterior")] = 0.1      # varillas: hipótesis
    cond[("electronica", "posterior")] = 0.1
    cond[("bateria", "electronica")] = g_bat     # soportes aislantes
    # radiación interna de la pila de placas (área 0,088 m², ε 0,5)
    a_e, eps_e = 0.088, 0.5
    total = sum(n.area_ext for n in nodos)
    rad = {("electronica", n.nombre): T.SIGMA * eps_e * a_e
           * n.area_ext / total for n in nodos if n.area_ext}
    rad[("bateria", "electronica")] = T.SIGMA * 0.5 * 0.01
    b = c["beta"] if beta is None else beta
    return T.ModeloNodal(nodos, cond, rad, beta_deg=b, caso=caso,
                         calentador=CALENTADOR if calentador else None)


def ultima_orbita(m, n_orb=12):
    ts, temp, cal = m.simular(n_orb)
    n = len(ts) // n_orb
    t, c = temp[-n:], cal[-n:]
    nombres = [x.nombre for x in m.nodos]
    return {"nodos": nombres, "min": t.min(0).tolist(),
            "max": t.max(0).tolist(), "media": t.mean(0).tolist(),
            "cal_frac": float(c.mean()),
            "t_min": (ts[-n:] - ts[-n]).tolist()[::6],
            "serie": t[::6].tolist()}


def un_nodo():
    """El 3U entero isotermo, girando al azar: caso caliente y frío."""
    area = 2 * (LX * LY + LX * LZ + LY * LZ)
    out = {}
    for caso, (b, q) in {"caliente": (75.0, 5.0),
                         "frio": (0.0, 1.5)}.items():
        m = T.UnNodo(area, 4.0, 900.0, *T.ACABADOS[ACABADO],
                     q_int_w=q, beta_deg=b, caso=caso)
        ts, temp = m.simular(8)
        n = len(ts) // 8
        out[caso] = {"min_c": float(temp[-n:].min() - T.K0),
                     "max_c": float(temp[-n:].max() - T.K0),
                     "tau_min": m.tau_s(float(temp[-n:].mean())) / 60,
                     "t_h": (ts / 3600).tolist()[::12],
                     "temp_c": (temp - T.K0).tolist()[::12]}
    out["area_m2"] = area
    return out


def barrido_acabados():
    """Temperatura media de un nodo que gira, para cada acabado."""
    area = 2 * (LX * LY + LX * LZ + LY * LZ)
    r = {}
    for nom, (a, e) in T.ACABADOS.items():
        fila = {}
        for caso, (b, q) in {"caliente": (75.0, 5.0),
                             "frio": (0.0, 1.5)}.items():
            m = T.UnNodo(area, 4.0, 900.0, a, e, q_int_w=q, beta_deg=b,
                         caso=caso)
            ts, temp = m.simular(8, dt=30.0)
            n = len(ts) // 8
            fila[caso] = float(temp[-n:].mean() - T.K0)
        r[nom] = {"alfa": a, "eps": e, **fila}
    return r


def main():
    res = {"un_nodo": un_nodo(), "acabados": barrido_acabados(),
           "f_tierra": {}, "n_nodos": {}}
    for psi in (0, 45, 90, 135, 180):
        res["f_tierra"][psi] = T.f_placa_tierra(500.0, psi)
    res["f_medio"] = T.f_medio_tierra(500.0)
    for caso in ("caliente", "frio"):
        res["n_nodos"][caso] = ultima_orbita(modelo(caso))
    res["n_nodos"]["frio_sin_cal"] = ultima_orbita(
        modelo("frio", calentador=False))
    (REPO / "resultados/11_modelo_termico.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    for caso, d in res["n_nodos"].items():
        print(caso, f"calentador {100 * d['cal_frac']:.0f} %")
        for nom, lo, hi in zip(d["nodos"], d["min"], d["max"]):
            print(f"  {nom:12s} {lo:7.1f} {hi:7.1f} °C")
    u = res["un_nodo"]
    print("1 nodo:", {k: (round(v["min_c"], 1), round(v["max_c"], 1))
                      for k, v in u.items() if k != "area_m2"})
    return 0


if __name__ == "__main__":
    np.seterr(all="raise")
    sys.exit(main())
