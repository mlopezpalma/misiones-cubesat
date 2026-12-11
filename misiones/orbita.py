"""Mecánica orbital para el ingeniero de sistemas: Kepler, J2, periodo y
visibilidad desde una estación terrena.

Unidades: km, s y rad salvo que el nombre diga otra cosa (``_deg``,
``_min``, ``_dia``). Los ángulos de entrada de las funciones de
visibilidad van en grados porque así se dan las estaciones.

Fuentes (investigacion/fuentes-verificadas.md):
- NGA, *World Geodetic System 1984*, NGA.STND.0036_1.0.0_WGS84
  (8 de julio de 2014): GM = 3,986004418·10¹⁴ m³/s²,
  a = 6 378 137 m, 1/f = 298,257223563, ω = 7,292115·10⁻⁵ rad/s.
- EGM2008 (Pavlis et al., 2012, doi:10.1029/2011JB008916): coeficiente
  normalizado C̄₂₀ = −4,84165143790815·10⁻⁴, de modo que
  J₂ = −√5·C̄₂₀ ≈ 1,08263·10⁻³ (coeficientes «tide-free»).
- Vallado, *Fundamentals of Astrodynamics and Applications*, 4.ª ed.
  (2013): tasas seculares de J₂ (ec. 9-41), GMST de la IAU-82
  (ec. 3-47) y geometría de visibilidad.
- Año trópico de 365,2421897 días (movimiento medio del Sol que exige
  una órbita heliosíncrona).
"""
import math

import numpy as np

MU = 398600.4418                 # km³/s², WGS 84
R_T = 6378.137                   # km, radio ecuatorial WGS 84
F_T = 1 / 298.257223563          # aplanamiento WGS 84
E2_T = F_T * (2 - F_T)           # excentricidad² del elipsoide
OMEGA_T = 7.292115e-5            # rad/s, rotación de la Tierra (WGS 84)
C20_EGM2008 = -4.84165143790815e-4
J2 = -math.sqrt(5) * C20_EGM2008     # ≈ 1,08263·10⁻³
ANIO_TROPICO_DIAS = 365.2421897
DIA_S = 86400.0
OMEGA_SOL = 2 * math.pi / (ANIO_TROPICO_DIAS * DIA_S)   # rad/s


# ------------------------------------------------------------- Kepler
def periodo(a_km, mu=MU):
    """Periodo kepleriano en s: T = 2π·√(a³/μ) (tercera ley)."""
    return 2 * math.pi * math.sqrt(a_km ** 3 / mu)


def semieje_de_periodo(t_s, mu=MU):
    """Semieje mayor en km de una órbita de periodo t_s."""
    return (mu * (t_s / (2 * math.pi)) ** 2) ** (1 / 3)


def movimiento_medio(a_km, mu=MU):
    """n = √(μ/a³) en rad/s."""
    return math.sqrt(mu / a_km ** 3)


def velocidad_circular(r_km, mu=MU):
    """v = √(μ/r) en km/s."""
    return math.sqrt(mu / r_km)


def vis_viva(r_km, a_km, mu=MU):
    """Velocidad en km/s a distancia r de una órbita de semieje a:
    v² = μ·(2/r − 1/a). Conservación de la energía."""
    return math.sqrt(mu * (2 / r_km - 1 / a_km))


def resolver_kepler(m, e, tol=1e-12, itmax=50):
    """Anomalía excéntrica E de M = E − e·sen E por Newton (e < 1)."""
    if not 0 <= e < 1:
        raise ValueError("solo órbitas elípticas: 0 ≤ e < 1")
    m = math.fmod(m, 2 * math.pi)
    ex = m if e < 0.8 else math.pi
    for _ in range(itmax):
        d = (ex - e * math.sin(ex) - m) / (1 - e * math.cos(ex))
        ex -= d
        if abs(d) < tol:
            return ex
    raise RuntimeError("Kepler no converge")


def verdadera_de_excentrica(ex, e):
    """Anomalía verdadera ν a partir de E."""
    return 2 * math.atan2(math.sqrt(1 + e) * math.sin(ex / 2),
                          math.sqrt(1 - e) * math.cos(ex / 2))


def excentrica_de_verdadera(nu, e):
    return 2 * math.atan2(math.sqrt(1 - e) * math.sin(nu / 2),
                          math.sqrt(1 + e) * math.cos(nu / 2))


def media_de_verdadera(nu, e):
    ex = excentrica_de_verdadera(nu, e)
    return ex - e * math.sin(ex)


def _rot3(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def _rot1(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]])


def elementos_a_estado(a, e, i, raan, argp, nu, mu=MU):
    """Posición (km) y velocidad (km/s) inerciales a partir de los
    elementos clásicos (ángulos en rad)."""
    p = a * (1 - e * e)
    r_pf = p / (1 + e * math.cos(nu)) * np.array(
        [math.cos(nu), math.sin(nu), 0.0])
    v_pf = math.sqrt(mu / p) * np.array(
        [-math.sin(nu), e + math.cos(nu), 0.0])
    q = _rot3(raan) @ _rot1(i) @ _rot3(argp)
    return q @ r_pf, q @ v_pf


def estado_a_elementos(r, v, mu=MU):
    """Elementos clásicos (a, e, i, Ω, ω, ν) a partir de r y v."""
    r, v = np.asarray(r, float), np.asarray(v, float)
    rn, vn = np.linalg.norm(r), np.linalg.norm(v)
    h = np.cross(r, v)
    hn = np.linalg.norm(h)
    nvec = np.cross([0.0, 0.0, 1.0], h)
    nn = np.linalg.norm(nvec)
    evec = ((vn * vn - mu / rn) * r - np.dot(r, v) * v) / mu
    e = np.linalg.norm(evec)
    a = 1 / (2 / rn - vn * vn / mu)
    i = math.acos(h[2] / hn)
    raan = (math.atan2(nvec[1], nvec[0]) % (2 * math.pi)
            if nn > 1e-12 else 0.0)
    if e > 1e-10 and nn > 1e-12:
        argp = math.acos(np.clip(np.dot(nvec, evec) / (nn * e), -1, 1))
        if evec[2] < 0:
            argp = 2 * math.pi - argp
        nu = math.acos(np.clip(np.dot(evec, r) / (e * rn), -1, 1))
        if np.dot(r, v) < 0:
            nu = 2 * math.pi - nu
    else:   # circular: ω = 0 y ν = argumento de latitud
        argp = 0.0
        ref = nvec / nn if nn > 1e-12 else np.array([1.0, 0.0, 0.0])
        nu = math.acos(np.clip(np.dot(ref, r) / rn, -1, 1))
        if r[2] < 0:
            nu = 2 * math.pi - nu
    return a, e, i, raan, argp, nu


# ------------------------------------------------------------------- J2
def tasas_j2(a, e, i, mu=MU, j2=J2, re=R_T):
    """Derivadas seculares por J₂ en rad/s: (dΩ/dt, dω/dt, dM/dt − n).

    Primer orden en J₂, promediadas en una órbita (Vallado, ec. 9-41).
    El abultamiento ecuatorial ejerce un par sobre el plano orbital:
    el nodo regresa (dΩ/dt < 0) si i < 90° y avanza si i > 90°.
    """
    n = movimiento_medio(a, mu)
    p = a * (1 - e * e)
    k = 1.5 * n * j2 * (re / p) ** 2
    ci = math.cos(i)
    draan = -k * ci
    dargp = k * (2 - 2.5 * math.sin(i) ** 2)
    dm = k * math.sqrt(1 - e * e) * (1 - 1.5 * math.sin(i) ** 2)
    return draan, dargp, dm


def grados_por_dia(rad_s):
    return math.degrees(rad_s) * DIA_S


def inclinacion_heliosincrona(h_km, e=0.0):
    """Inclinación (rad) que hace dΩ/dt igual al movimiento medio del
    Sol (≈ 0,9856°/día hacia el este). Siempre retrógrada (> 90°)."""
    a = R_T + h_km
    n = movimiento_medio(a)
    p = a * (1 - e * e)
    ci = -OMEGA_SOL / (1.5 * n * J2 * (R_T / p) ** 2)
    if abs(ci) > 1:
        raise ValueError("no hay órbita heliosíncrona a esa altitud")
    return math.acos(ci)


def propagar_j2(elem, t_s, mu=MU, n_total=None):
    """Propagación kepleriana con las tasas seculares de J₂.

    elem = (a, e, i, Ω, ω, M0) con ángulos en rad. Devuelve r y v
    inerciales en t_s segundos. Ignora términos periódicos de J₂
    (amplitud de unos km en LEO) y el rozamiento.
    n_total (rad/s): ritmo total de la anomalía media si ya se conoce,
    como el movimiento medio de un TLE u OMM, que ya incluye el efecto
    de J₂ sobre M; sin él, se usa √(μ/a³) + dM/dt de J₂.
    """
    a, e, i, raan0, argp0, m0 = elem
    draan, dargp, dm = tasas_j2(a, e, i, mu)
    n = movimiento_medio(a, mu)
    m = m0 + (n + dm if n_total is None else n_total) * t_s
    ex = resolver_kepler(m, e)
    nu = verdadera_de_excentrica(ex, e)
    return elementos_a_estado(a, e, i, raan0 + draan * t_s,
                              argp0 + dargp * t_s, nu, mu)


def propagar_kepler(elem, t_s, mu=MU):
    """Como propagar_j2 pero sin J₂ (problema de dos cuerpos)."""
    a, e, i, raan, argp, m0 = elem
    m = m0 + movimiento_medio(a, mu) * t_s
    nu = verdadera_de_excentrica(resolver_kepler(m, e), e)
    return elementos_a_estado(a, e, i, raan, argp, nu, mu)


# ------------------------------------------------------ tiempo y marcos
def fecha_juliana(an, mes, dia, h=0, mi=0, s=0.0):
    """Fecha juliana (calendario gregoriano, 1900–2100)."""
    return (367 * an - int(7 * (an + int((mes + 9) / 12)) / 4)
            + int(275 * mes / 9) + dia + 1721013.5
            + ((s / 60 + mi) / 60 + h) / 24)


def gmst(jd_ut1):
    """Tiempo sidéreo medio de Greenwich en rad (IAU-82)."""
    t = (jd_ut1 - 2451545.0) / 36525
    seg = (67310.54841 + (876600 * 3600 + 8640184.812866) * t
           + 0.093104 * t * t - 6.2e-6 * t ** 3)
    return math.radians((seg % 86400) / 240.0) % (2 * math.pi)


def eci_a_ecef(r, theta):
    """Gira r (inercial, ecuador y equinoccio del instante) a un marco
    fijo a la Tierra con el ángulo sidéreo theta (solo rotación)."""
    return _rot3(-theta) @ np.asarray(r, float)


def geodesicas_a_ecef(lat_deg, lon_deg, h_km=0.0):
    """Posición ECEF (km) de un punto sobre el elipsoide WGS 84."""
    la, lo = math.radians(lat_deg), math.radians(lon_deg)
    n = R_T / math.sqrt(1 - E2_T * math.sin(la) ** 2)
    return np.array([(n + h_km) * math.cos(la) * math.cos(lo),
                     (n + h_km) * math.cos(la) * math.sin(lo),
                     (n * (1 - E2_T) + h_km) * math.sin(la)])


def ecef_a_geodesicas(r):
    """(lat°, lon°, h km) de un punto ECEF, por iteración (WGS 84)."""
    x, y, z = r
    lon = math.atan2(y, x)
    p = math.hypot(x, y)
    lat = math.atan2(z, p * (1 - E2_T))
    for _ in range(8):
        n = R_T / math.sqrt(1 - E2_T * math.sin(lat) ** 2)
        h = p / math.cos(lat) - n
        lat = math.atan2(z, p * (1 - E2_T * n / (n + h)))
    return math.degrees(lat), math.degrees(lon), h


def ver_desde(r_ecef, lat_deg, lon_deg, h_km=0.0):
    """Elevación (°), azimut (°, desde el norte hacia el este) y
    distancia (km) de un satélite visto desde una estación."""
    d = np.asarray(r_ecef, float) - geodesicas_a_ecef(lat_deg, lon_deg,
                                                      h_km)
    la, lo = math.radians(lat_deg), math.radians(lon_deg)
    este = np.array([-math.sin(lo), math.cos(lo), 0.0])
    norte = np.array([-math.sin(la) * math.cos(lo),
                      -math.sin(la) * math.sin(lo), math.cos(la)])
    arriba = np.array([math.cos(la) * math.cos(lo),
                       math.cos(la) * math.sin(lo), math.sin(la)])
    rho = np.linalg.norm(d)
    el = math.degrees(math.asin(np.dot(d, arriba) / rho))
    az = math.degrees(math.atan2(np.dot(d, este),
                                 np.dot(d, norte))) % 360
    return el, az, rho


# ------------------------------------ visibilidad (Tierra esférica)
def angulo_central_max(h_km, el_min_deg=0.0):
    """Semiángulo λ (rad) del círculo de visibilidad: desde el centro
    de la Tierra, separación máxima entre estación y punto subsatélite
    para ver el satélite con elevación ≥ el_min."""
    el = math.radians(el_min_deg)
    eta = math.asin(R_T * math.cos(el) / (R_T + h_km))  # nadir
    return math.pi / 2 - el - eta


def distancia_oblicua(h_km, el_deg):
    """Distancia estación–satélite (km) con elevación el (Tierra
    esférica): ley del coseno en el triángulo centro–estación–
    satélite. Acepta arrays."""
    el = np.radians(el_deg)
    r = R_T + h_km
    return np.sqrt(r * r - (R_T * np.cos(el)) ** 2) - R_T * np.sin(el)


def duracion_paso_max(h_km, el_min_deg=0.0):
    """Duración (s) del paso cenital de una órbita circular, sin
    corregir por la rotación de la Tierra: 2λ/n."""
    return 2 * angulo_central_max(h_km, el_min_deg) / movimiento_medio(
        R_T + h_km)


def fraccion_area_visible(h_km, el_min_deg=0.0):
    """Fracción de la superficie terrestre dentro del círculo de
    visibilidad: (1 − cos λ)/2."""
    return (1 - math.cos(angulo_central_max(h_km, el_min_deg))) / 2


def deriva_traza_km(h_km, i):
    """Separación en el ecuador (km) entre trazas de órbitas sucesivas
    por la rotación terrestre y la regresión nodal de J₂."""
    a = R_T + h_km
    draan, _, _ = tasas_j2(a, 0.0, i)
    return (OMEGA_T - draan) * periodo(a) * R_T
