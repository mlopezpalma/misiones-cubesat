"""Laboratorio 9: frecuencia propia de un panel solar desplegable con
un modelo simple (fórmula) y con un modelo numérico (FEM y diferencias
finitas), y su convergencia.

Panel de ejemplo (hipótesis del libro): placa de Al 6061-T6 de
326,5 × 82,6 × 1,6 mm (cabe sobre la cara larga de un 3U, con 7 mm de
margen a cada lado), con dos células AZUR 6x12 con vidrio
(1,23 kg/m² sobre su área).
  1. Plegado: la placa apoyada en sus cuatro bordes sobre la
     estructura; o sujeta solo por sus dos extremos (viga apoyada).
  2. Desplegado: voladizo desde la bisagra, empotrado o con un muelle
     de giro en la raíz.
Escribe resultados/09_panel.json.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import estructura as E  # noqa: E402
from misiones.energia import AREA_CELULA_M2  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
L, B, H = 0.3265, 0.0826, 1.6e-3          # m
N_CEL = 2
MAT = E.AL6061


def propiedades(h=H, n_cel=N_CEL):
    """Masa por unidad de longitud, EI y masa extra por área."""
    m_cel = n_cel * AREA_CELULA_M2 * E.MASA_CIC_KG_M2      # kg
    m_lin = MAT.rho * B * h + m_cel / L                     # kg/m
    ei = MAT.E * B * h ** 3 / 12                            # N·m²
    extra = m_cel / (L * B)                                 # kg/m²
    return m_lin, ei, extra


def plegado(h=H):
    m_lin, ei, extra = propiedades(h)
    f_ss = E.f_placa_apoyada(L, B, h, MAT, extra)
    fd = {n: E.fd_placa_apoyada(L, B, h, MAT, extra,
                                nx=round(n * L / B), ny=n)
          for n in (3, 6, 12, 24)}      # n: puntos a lo ancho
    # sujeto solo en los extremos: viga apoyada, ω = π²·√(EI/(mL⁴))
    f_dos = math.pi * math.sqrt(ei / (m_lin * L ** 4)) / 2
    return {"f_placa_hz": f_ss, "fd_hz": fd, "f_dos_apoyos_hz": f_dos}


def desplegado(h=H):
    m_lin, ei, _ = propiedades(h)
    f_an = [E.f_voladizo(L, ei, m_lin, k) for k in (1, 2, 3)]
    fem = {n: E.fem_voladizo(L, ei, m_lin, n).tolist()
           for n in (1, 2, 4, 8, 16)}
    kb = [0.1, 0.3, 1, 3, 10, 30, 100, 1000]
    bis = {k: float(E.fem_voladizo(L, ei, m_lin, 16, k_bisagra=k)[0])
           for k in kb}
    f16, modos = E.fem_voladizo(L, ei, m_lin, 16, devolver_modos=True)
    return {"f_analitica_hz": f_an, "fem_hz": fem, "bisagra_hz": bis,
            "modos": modos.T.tolist()}


def main():
    m_lin, ei, extra = propiedades()
    res = {
        "panel_m": [L, B, H], "material": MAT.nombre,
        "E_pa": MAT.E, "rho": MAT.rho, "nu": MAT.nu,
        "masa_kg": m_lin * L, "m_lin": m_lin, "ei": ei,
        "plegado": plegado(), "desplegado": desplegado(),
        "espesores_mm": {},
    }
    for hm in (1.0, 1.6, 2.0, 3.0):
        h = hm / 1e3
        res["espesores_mm"][hm] = {
            "plegado": plegado(h)["f_placa_hz"],
            "desplegado": desplegado(h)["f_analitica_hz"][0],
            "masa_kg": propiedades(h)[0] * L}
    (REPO / "resultados/09_panel.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    p, d = res["plegado"], res["desplegado"]
    print(f"masa {res['masa_kg'] * 1e3:.1f} g")
    print(f"plegado: placa {p['f_placa_hz']:.1f} Hz; "
          f"dos apoyos {p['f_dos_apoyos_hz']:.1f} Hz")
    for n, f in p["fd_hz"].items():
        print(f"  dif. finitas {n:3d}: {f:.1f} Hz")
    print(f"desplegado: voladizo {d['f_analitica_hz'][0]:.2f} Hz")
    for n, f in d["fem_hz"].items():
        print(f"  FEM {n:2d} elementos: {f[0]:.4f} Hz")
    return 0


if __name__ == "__main__":
    sys.exit(main())
