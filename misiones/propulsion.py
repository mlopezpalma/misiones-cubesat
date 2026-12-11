"""Propulsión: ecuación del cohete, gas frío, propulsión eléctrica y
maniobras de un CubeSat (mantenimiento, evasión y desorbitado).

Unidades SI salvo que el nombre diga otra cosa (km, km/s en órbitas).

Fuentes e hipótesis (investigacion/fuentes-verificadas.md):
- g₀ = 9,80665 m/s² (gravedad normal, exacta por definición) y
  R = 8,314462618 J/(mol·K) (exacta desde el SI de 2019).
- Velocidad de salida de una tobera ideal (gas perfecto, expansión
  isentrópica, flujo unidimensional): Sutton y Biblarz, *Rocket
  Propulsion Elements*, 9.ª ed., Wiley (2016), cap. 3.
- Rangos de impulso específico de la NASA, *State-of-the-Art of Small
  Spacecraft Technology*, cap. 4 (edición de mayo de 2026): gas frío
  40–110 s; hidracina 180–285 s (200–235 s en los de clase de 1 N);
  monopropulsantes alternativos y verdes 150–310 s; electrospray
  225–3000 s; iones 500–3000 s; Hall 200–1920 s.
- AF-M315E frente a hidracina: un 5 % más de Isp y un 46 % más de
  densidad (Masse et al., NASA NTRS 20170001286).
- Ecuaciones de Clohessy-Wiltshire para el movimiento relativo en una
  órbita circular (Clohessy y Wiltshire, 1960, J. Aerospace Sci.
  27(9), 653-658).
"""
import math

from misiones.atmosfera import ANIO_S, densidad
from misiones.orbita import MU, R_T

from misiones.lanzamiento import G0  # noqa: E402  m/s², gravedad normal
R_GAS = 8.314462618          # J/(mol·K)


# ---------------------------------------------- la ecuación del cohete
def delta_v(isp_s, m0, mf):
    """Tsiolkovski: Δv = g₀·Isp·ln(m₀/m_f), en m/s."""
    return G0 * isp_s * math.log(m0 / mf)


def masa_propulsante(dv, isp_s, m0):
    """Masa de propulsante (kg) para un Δv (m/s) desde una masa m₀:
    m₀·(1 − exp(−Δv/(g₀·Isp)))."""
    return m0 * (1 - math.exp(-dv / (G0 * isp_s)))


# ----------------------------------------------------------- gas frío
def v_salida_ideal(gamma, masa_molar_kg, t0_k, pe_p0=0.0):
    """Velocidad de salida (m/s) de una tobera ideal:
    vₑ = √(2γ/(γ − 1)·R·T₀/M·(1 − (pₑ/p₀)^((γ − 1)/γ))).
    Con pₑ/p₀ = 0, la expansión infinita (el máximo teórico)."""
    k = (gamma - 1) / gamma
    return math.sqrt(2 / k * R_GAS * t0_k / masa_molar_kg
                     * (1 - pe_p0 ** k))


def isp_ideal(gamma, masa_molar_kg, t0_k, pe_p0=0.0):
    return v_salida_ideal(gamma, masa_molar_kg, t0_k, pe_p0) / G0


def masa_gas(p_pa, vol_m3, masa_molar_kg, t_k):
    """Masa de gas ideal en un depósito: p·V·M/(R·T)."""
    return p_pa * vol_m3 * masa_molar_kg / (R_GAS * t_k)


# ------------------------------------------------- propulsión eléctrica
def empuje_electrico(p_w, isp_s, eficiencia):
    """Empuje (N) con una potencia eléctrica P: F = 2·η·P/(g₀·Isp).
    La potencia del chorro es F·vₑ/2; a igual potencia, más Isp da
    menos empuje."""
    return 2 * eficiencia * p_w / (G0 * isp_s)


def tiempo_maniobra(dv, masa_kg, empuje_n):
    """Tiempo de encendido (s) para un Δv pequeño frente a vₑ."""
    return masa_kg * dv / empuje_n


# ---------------------------------------------------------- maniobras
def v_circular(h_km):
    return math.sqrt(MU / (R_T + h_km)) * 1e3


def dv_arrastre_anual(h_km, b_kgm2, escenario="medio"):
    """Δv (m/s por año) para compensar la resistencia en una órbita
    circular: la deceleración es ρ·v²/(2B), con B = m/(C_D·A)."""
    v = v_circular(h_km)
    a = float(densidad(h_km, escenario)) * v ** 2 / (2 * b_kgm2)
    return a * ANIO_S


def dv_hohmann(h1_km, h2_km):
    """Δv total (m/s) entre dos órbitas circulares por una elipse de
    transferencia (dos impulsos)."""
    r1, r2 = R_T + h1_km, R_T + h2_km
    at = (r1 + r2) / 2
    v1 = math.sqrt(MU / r1)
    v2 = math.sqrt(MU / r2)
    vt1 = math.sqrt(MU * (2 / r1 - 1 / at))
    vt2 = math.sqrt(MU * (2 / r2 - 1 / at))
    return (abs(vt1 - v1) + abs(v2 - vt2)) * 1e3


def dv_bajar_perigeo(h_km, hp_km):
    """Δv (m/s) de un solo impulso que baja el perigeo de una órbita
    circular a h_p (el apogeo se queda en h)."""
    r, rp = R_T + h_km, R_T + hp_km
    a = (r + rp) / 2
    return (math.sqrt(MU / r) - math.sqrt(MU * (2 / r - 1 / a))) * 1e3


def separacion_cw(dv_ms, h_km, t_s):
    """Desplazamiento radial y a lo largo de la traza (m) tras un
    impulso tangencial Δv (Clohessy-Wiltshire):
    x = (2Δv/n)(1 − cos nt), y = (4Δv/n)·sen nt − 3Δv·t.
    Acelerar hacia delante sube la órbita y el satélite se retrasa."""
    n = math.sqrt(MU / (R_T + h_km) ** 3)
    x = 2 * dv_ms / n * (1 - math.cos(n * t_s))
    y = 4 * dv_ms / n * math.sin(n * t_s) - 3 * dv_ms * t_s
    return x, y
