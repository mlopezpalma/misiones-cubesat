"""Geometría de la misión: el Sol, el ángulo beta, los eclipses, los
pasos sobre una estación terrena y la franja de la carga útil.

Unidades: km, s y grados salvo que el nombre diga otra cosa (``_rad``).
Usa misiones/orbita.py (constantes WGS 84, propagación con J₂, tiempo
sidéreo y elevación desde una estación) sin cambiarlo.

Fuentes (investigacion/fuentes-verificadas.md):
- Posición del Sol: U.S. Naval Observatory, «Computing Approximate Solar
  Coordinates» (aa.usno.navy.mil/faq/sun_approx), consultado el
  2026-12-10: unos 1′ de precisión dentro de dos siglos alrededor
  de 2000.
- Geometría de visibilidad, duración de un paso y ángulo beta:
  Wertz, Everett y Puschell (eds.), *Space Mission Engineering: The New
  SMAD* (Microcosm, 2011), cap. 8 y 9; Vallado, *Fundamentals of
  Astrodynamics and Applications*, 4.ª ed. (2013), cap. 5.
- Sombra de la Tierra: cilindro de radio R_T (sin penumbra ni
  achatamiento), la misma hipótesis que el capítulo 1.
"""
import math

import numpy as np

from misiones.orbita import (MU, R_T, eci_a_ecef, fecha_juliana, gmst,
                             movimiento_medio, propagar_j2, ver_desde)

# ----------------------------------------------------------- el Sol
def sol(jd):
    """Ascensión recta (°), declinación (°) y distancia (UA) del Sol
    (fórmulas de baja precisión del USNO; ecuador y equinoccio del
    día)."""
    d = jd - 2451545.0
    g = math.radians((357.529 + 0.98560028 * d) % 360)
    q = (280.459 + 0.98564736 * d) % 360
    lam = math.radians(q + 1.915 * math.sin(g)
                       + 0.020 * math.sin(2 * g))
    eps = math.radians(23.439 - 0.00000036 * d)
    ra = math.degrees(math.atan2(math.cos(eps) * math.sin(lam),
                                 math.cos(lam))) % 360
    dec = math.degrees(math.asin(math.sin(eps) * math.sin(lam)))
    dist = 1.00014 - 0.01671 * math.cos(g) - 0.00014 * math.cos(2 * g)
    return ra, dec, dist


def sol_unitario(jd):
    """Vector unitario Tierra→Sol en el marco inercial del día."""
    ra, dec, _ = sol(jd)
    a, d = math.radians(ra), math.radians(dec)
    return np.array([math.cos(d) * math.cos(a),
                     math.cos(d) * math.sin(a),
                     math.sin(d)])


# ------------------------------------------------------ beta y eclipses
def normal_orbita(i_deg, raan_deg):
    """Vector unitario normal al plano de la órbita (h/|h|)."""
    i, o = math.radians(i_deg), math.radians(raan_deg)
    return np.array([math.sin(i) * math.sin(o),
                     -math.sin(i) * math.cos(o),
                     math.cos(i)])


def angulo_beta(i_deg, raan_deg, jd):
    """Ángulo beta (°): el del Sol sobre el plano de la órbita, positivo
    hacia el lado de la normal h. β = arcsen(n·s)."""
    x = float(np.dot(normal_orbita(i_deg, raan_deg), sol_unitario(jd)))
    return math.degrees(math.asin(max(-1.0, min(1.0, x))))


def beta_critico(h_km):
    """|β| por encima del cual una órbita circular no tiene eclipse
    (sombra cilíndrica): arcsen(R_T/r)."""
    return math.degrees(math.asin(R_T / (R_T + h_km)))


def fraccion_eclipse(h_km, beta_deg):
    """Fracción de una órbita circular en sombra cilíndrica.

    El satélite está en sombra si su proyección sobre el plano
    perpendicular al Sol cae dentro del disco de radio R_T y está en
    el lado nocturno. Con β = 0 da arcsen(R_T/r)/π (capítulo 1)."""
    r = R_T + h_km
    b = math.radians(beta_deg)
    if abs(beta_deg) >= beta_critico(h_km):
        return 0.0
    x = math.sqrt(r * r - R_T * R_T) / (r * math.cos(b))
    return math.acos(min(1.0, x)) / math.pi


def raan_para_ltan(ltan_h, jd):
    """Ascensión recta del nodo ascendente (°) que da una hora local
    media del nodo ascendente (LTAN) en la fecha jd."""
    d = jd - 2451545.0
    q = (280.459 + 0.98564736 * d) % 360   # Sol medio
    return (q + 15.0 * (ltan_h - 12.0)) % 360


# -------------------------------------------------- visibilidad y pasos
def angulo_nadir(h_km, el_deg):
    """Ángulo η (°) entre el nadir del satélite y la estación vista con
    elevación ε: sen η = (R_T/r)·cos ε (teorema del seno)."""
    return math.degrees(math.asin(R_T / (R_T + h_km)
                                  * math.cos(math.radians(el_deg))))


def angulo_central(h_km, el_deg):
    """Ángulo central λ (°) estación–punto subsatélite con elevación ε:
    λ = 90° − ε − η."""
    return 90.0 - el_deg - angulo_nadir(h_km, el_deg)


def duracion_paso(h_km, el_min_deg, el_max_deg):
    """Duración (s) de un paso con elevación máxima el_max, sin rotación
    terrestre: el satélite recorre el arco que la circunferencia de
    visibilidad (radio λ_max) corta en un círculo máximo que pasa a
    λ_min de la estación. T = (2/n)·arccos(cos λ_max / cos λ_min)."""
    if el_max_deg < el_min_deg:
        return 0.0
    lmax = math.radians(angulo_central(h_km, el_min_deg))
    lmin = math.radians(angulo_central(h_km, el_max_deg))
    n = movimiento_medio(R_T + h_km)
    return 2 * math.acos(min(1.0, math.cos(lmax) / math.cos(lmin))) / n


def elevacion(elem, jd0, t_s, lat, lon, h_est_km=0.0):
    """Elevación (°), azimut (°) y distancia (km) del satélite en t_s
    segundos tras jd0, vista desde la estación."""
    r, _ = propagar_j2(elem, t_s)
    rf = eci_a_ecef(r, gmst(jd0 + t_s / 86400.0))
    return ver_desde(rf, lat, lon, h_est_km)


def buscar_pasos(elem, jd0, dias, lat, lon, h_est_km=0.0, el_min=10.0,
                 paso_s=20.0):
    """Lista de pasos con elevación ≥ el_min durante «dias» días.

    Muestrea la elevación cada paso_s segundos y afina el principio y el
    final por bisección (1 s). Para cada paso devuelve un diccionario
    con aos y los (s desde jd0), duración (s), elevación máxima (°) y
    distancia mínima (km). Con paso_s = 20 s no se pierde ningún paso
    de más de unos 40 s."""
    def el(t):
        return elevacion(elem, jd0, t, lat, lon, h_est_km)[0] - el_min

    def borde(t1, t2):
        f1 = el(t1)
        while t2 - t1 > 1.0:
            m = (t1 + t2) / 2
            if (el(m) > 0) == (f1 > 0):
                t1 = m
            else:
                t2 = m
        return (t1 + t2) / 2

    ts = np.arange(0.0, dias * 86400.0 + paso_s, paso_s)
    vals = [elevacion(elem, jd0, t, lat, lon, h_est_km) for t in ts]
    e = np.array([v[0] for v in vals]) - el_min
    pasos, i = [], 0
    while i < len(ts):
        if e[i] > 0:
            j = i
            while j + 1 < len(ts) and e[j + 1] > 0:
                j += 1
            aos = borde(ts[i - 1], ts[i]) if i > 0 else ts[i]
            los = borde(ts[j], ts[j + 1]) if j + 1 < len(ts) else ts[j]
            # elevación máxima: muestreo fino alrededor del máximo
            k = i + int(np.argmax(e[i:j + 1]))
            fino = np.linspace(ts[max(k - 1, 0)],
                               ts[min(k + 1, len(ts) - 1)], 41)
            sub = [elevacion(elem, jd0, t, lat, lon, h_est_km)
                   for t in fino]
            pasos.append({"aos_s": float(aos), "los_s": float(los),
                          "duracion_s": float(los - aos),
                          "el_max": float(max(s[0] for s in sub)),
                          "dist_min_km": float(min(s[2] for s in sub))})
            i = j + 1
        i += 1
    return pasos


# ------------------------------------------------------------ cobertura
def franja(h_km, eta_deg):
    """Anchura (km, sobre la superficie) de la franja que ve un
    instrumento que apunta al nadir con semiángulo η: el borde se ve
    con elevación ε = arccos((r/R_T)·sen η) y λ = 90° − η − ε."""
    r = R_T + h_km
    s = r / R_T * math.sin(math.radians(eta_deg))
    if s >= 1:
        raise ValueError("el borde del campo no toca la Tierra")
    eps = math.degrees(math.acos(s))
    lam = math.radians(90.0 - eta_deg - eps)
    return 2 * R_T * lam


def jd(an, mes, dia, h=0, mi=0, s=0.0):
    """Atajo a orbita.fecha_juliana."""
    return fecha_juliana(an, mes, dia, h, mi, s)
