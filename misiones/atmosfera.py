"""Atmósfera, resistencia y vida orbital de un satélite en órbita baja.

Unidades: km, s, kg y m² salvo que el nombre diga otra cosa.

Fuentes (investigacion/fuentes-verificadas.md):
- Densidad: NRLMSIS 2.1 (Emmert et al., 2022, JGR Space Physics 127,
  e2022JA030896, doi:10.1029/2022JA030896; añade el NO a NRLMSIS 2.0,
  Emmert et al., 2021, doi:10.1029/2020EA001321), media global
  calculada con pymsis 0.13.0 por datos/generar_atmosfera_msis.py
  y guardada en datos/atmosfera_msis.csv. Escenarios del libro
  (hipótesis, no predicciones): bajo F10.7 = 70 sfu, Ap = 4;
  medio 140 sfu, Ap = 9; alto 200 sfu, Ap = 15.
- Ecuación de decaimiento de una órbita circular y coeficiente balístico
  B = m/(C_D·A): Vallado, *Fundamentals of Astrodynamics and
  Applications*, 4.ª ed. (2013), cap. 8 y 9; King-Hele, *Satellite
  Orbits in an Atmosphere* (1987).
- C_D = 2,2: valor habitual para flujo molecular libre en LEO (hipótesis
  del libro; el valor real va de 2 a 2,5 según forma y superficie).
"""
import csv
import math
from functools import lru_cache
from pathlib import Path

import numpy as np

from misiones.orbita import MU, R_T

CD = 2.2
# F10.7 de cada escenario, en sfu
ESCENARIOS = {"bajo": 70.0, "medio": 140.0, "alto": 200.0}
H_REENTRADA = 120.0     # km: por debajo, la caída dura horas
ANIO_S = 365.25 * 86400.0
_CSV = (Path(__file__).resolve().parents[1] / "datos"
        / "atmosfera_msis.csv")


@lru_cache(maxsize=1)
def tabla():
    """Columnas del CSV de NRLMSIS 2.1 como arrays de numpy."""
    with open(_CSV, encoding="utf-8") as f:
        filas = [ln for ln in f if not ln.startswith("#")]
    r = csv.DictReader(filas)
    datos = list(r)
    return {k: np.array([float(d[k]) for d in datos])
            for k in r.fieldnames}


def densidad(h_km, escenario="medio"):
    """Densidad total media global (kg/m³) a la altitud h, interpolando
    log ρ (la atmósfera es casi exponencial a trozos). Acepta arrays."""
    t = tabla()
    return np.exp(np.interp(h_km, t["alt_km"],
                            np.log(t[f"rho_{escenario}"])))


def densidad_f107(h_km, f107):
    """Densidad para un F10.7 cualquiera entre 70 y 200 sfu: interpola
    log ρ entre los tres escenarios (aproximación del libro)."""
    xs = [ESCENARIOS[k] for k in ("bajo", "medio", "alto")]
    ys = [math.log(float(densidad(h_km, k)))
          for k in ("bajo", "medio", "alto")]
    return math.exp(np.interp(f107, xs, ys))


def oxigeno(h_km, escenario="medio"):
    """Densidad numérica de oxígeno atómico (1/m³)."""
    t = tabla()
    return np.exp(np.interp(h_km, t["alt_km"],
                            np.log(t[f"nO_{escenario}"])))


def altura_escala(h_km, escenario="medio", dh=5.0):
    """H = −dh/d(ln ρ) en km, por diferencias centradas."""
    r1 = densidad(h_km - dh, escenario)
    r2 = densidad(h_km + dh, escenario)
    return 2 * dh / math.log(r1 / r2)


def coef_balistico(masa_kg, area_m2, cd=CD):
    """B = m/(C_D·A) en kg/m². Cuanto mayor, menos frena."""
    return masa_kg / (cd * area_m2)


def dadt(h_km, b, escenario="medio", rho=None):
    """da/dt (km/s) de una órbita circular: −ρ·√(μa)/B.

    Sale de igualar la potencia de la resistencia, −½ρv³C_D·A, a la
    derivada de la energía, E = −μm/(2a). Atmósfera sin rotación."""
    if rho is None:
        rho = densidad(h_km, escenario)
    a_m = (R_T + h_km) * 1e3
    return -rho * math.sqrt(MU * 1e9 * a_m) / b / 1e3


def vida_orbital(h0_km, b, escenario="medio", f107=None,
                 h_fin=H_REENTRADA, dt_dias=1.0, max_anios=300.0,
                 historia=False):
    """Años hasta bajar de h_fin desde una órbita circular a h0.

    Integra da/dt con paso adaptativo (el paso no deja bajar más de
    1 km). f107 puede ser una función t_años → F10.7 (ciclo solar).
    Con historia=True devuelve también (t_años, h_km) muestreados."""
    h, t = float(h0_km), 0.0
    ts, hs = [0.0], [h]
    tmax = max_anios * ANIO_S
    while h > h_fin and t < tmax:
        rho = (densidad_f107(h, f107(t / ANIO_S)) if f107
               else float(densidad(h, escenario)))
        v = dadt(h, b, rho=rho)
        dt = min(dt_dias * 86400.0, 1.0 / abs(v))
        h += v * dt
        t += dt
        if historia:
            ts.append(t / ANIO_S)
            hs.append(h)
    vida = t / ANIO_S if h <= h_fin else math.inf
    return (vida, np.array(ts), np.array(hs)) if historia else vida


def vida_exponencial(h0_km, b, escenario="medio"):
    """Aproximación analítica con atmósfera exponencial local:
    τ ≈ H·B/(ρ₀·√(μa)). Vale si H ≪ altitud y la caída la domina el
    primer tramo (subestima algo con ciclo solar)."""
    hh = altura_escala(h0_km, escenario) * 1e3
    rho = float(densidad(h0_km, escenario))
    a_m = (R_T + h0_km) * 1e3
    return hh * b / (rho * math.sqrt(MU * 1e9 * a_m)) / ANIO_S


def altitud_max(plazo_anios, b, escenario="medio", lo=200.0,
                hi=1000.0):
    """Altitud circular más alta (km) con vida orbital ≤ plazo
    (bisección; la vida crece con la altitud)."""
    for _ in range(40):
        m = (lo + hi) / 2
        if vida_orbital(m, b, escenario, dt_dias=5.0) > plazo_anios:
            hi = m
        else:
            lo = m
    return lo


def ciclo_solar(t_anios, fase_anios=0.0, periodo=11.0, bajo=70.0,
                alto=200.0):
    """F10.7 sinusoidal idealizado: mínimo en t = −fase (hipótesis)."""
    x = 2 * math.pi * (t_anios + fase_anios) / periodo
    return bajo + (alto - bajo) * (1 - math.cos(x)) / 2
