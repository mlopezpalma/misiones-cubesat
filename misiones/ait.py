"""Integración y pruebas (AIT): vibración aleatoria, ensayos de un
sistema sencillo, estadística de pruebas sin fallos, salas limpias y
constante de tiempo térmica en vacío.

Unidades: Hz, g (9,80665 m/s²), s, K y SI salvo que el nombre diga otra
cosa.

Fuentes (investigacion/fuentes-verificadas.md):
- Niveles de vibración aleatoria: NASA GSFC-STD-7000B (GEVS),
  28 de abril de 2021, tabla 2.4-3 (componentes de 22,7 kg o menos,
  en lanzador desechable). Calificación: 0,026 g²/Hz a 20 Hz,
  +6 dB/oct hasta 50 Hz, 0,16 g²/Hz de 50 a 800 Hz y −6 dB/oct
  hasta 0,026 g²/Hz a 2000 Hz (14,1 grms); aceptación, la mitad de
  ASD (10,0 grms). Tabla 2.4-4, mínimo de mano de obra: 0,01 g²/Hz
  a 20 Hz, +3 dB/oct hasta 0,04 g²/Hz de 80 a 500 Hz y −3 dB/oct
  hasta 0,01 g²/Hz a 2000 Hz (6,8 grms). Tabla 2.2-2: calificación
  = límite + 3 dB.
- Ecuación de Miles: Miles, J. W. (1954), «On structural fatigue under
  random loading», J. Aeronaut. Sci. 21(11), 753-762.
- Clases de sala limpia: ISO 14644-1:2015, Cn = 10ᴺ·(0,1/D)^2,08
  partículas/m³ (D en µm); la fórmula se comprobó en fuentes
  secundarias que la reproducen (la norma es de pago).
- Prueba sin fallos («success run»): R ≥ (1 − C)^(1/n), la binomial con
  cero fallos.
"""
import math

import numpy as np

# Tablas de GEVS (f en Hz, ASD en g²/Hz) y funciones de vibración
# aleatoria: una sola implementación, la del capítulo 8
# (misiones/lanzamiento.py), con el perfil como primer argumento.
from misiones.lanzamiento import (  # noqa: F401
    G0, GEVS_ACEPT, GEVS_CALIF, GEVS_MANO_OBRA, asd, grms, miles,
    pendiente_db_oct, senal_aleatoria)

SIGMA_SB = 5.670374419e-8    # W/(m²·K⁴), CODATA 2018
GEVS_GRMS = {"calificacion": 14.1, "aceptacion": 10.0, "mano_obra": 6.8}


# ------------------------------------------------ vibración aleatoria
def escalar_db(puntos, db):
    """Perfil desplazado db decibelios (en potencia: ×10^(db/10))."""
    k = 10 ** (db / 10)
    return [(f, a * k) for f, a in puntos]


def envolvente(p1, p2, f=None):
    """Envolvente (máximo punto a punto) de dos perfiles, muestreada
    en f (por defecto, 400 frecuencias logarítmicas de 20 a 2000 Hz)."""
    if f is None:
        f = np.geomspace(20.0, 2000.0, 400)
    return f, np.maximum(asd(p1, f), asd(p2, f))


def desplazamiento_rms(grms_resp, fn):
    """Desplazamiento relativo eficaz (m) de un oscilador que responde
    casi solo a su frecuencia propia: x = a/(2πfn)²."""
    return grms_resp * G0 / (2 * math.pi * fn) ** 2


def transmisibilidad(f, fn, zeta):
    """|H| de la aceleración absoluta de la masa frente a la de la base,
    oscilador con amortiguamiento viscoso y r = f/fn:
    √((1 + (2ζr)²)/((1 − r²)² + (2ζr)²))."""
    r = np.asarray(f, dtype=float) / fn
    num = 1 + (2 * zeta * r) ** 2
    den = (1 - r ** 2) ** 2 + (2 * zeta * r) ** 2
    return np.sqrt(num / den)


def respuesta(a_base, fs, fn, zeta):
    """Aceleración absoluta (g) de un oscilador con base excitada por
    a_base, calculada en frecuencia con la función de transferencia
    compleja H = (1 + 2jζr)/(1 − r² + 2jζr)."""
    n = len(a_base)
    f = np.fft.rfftfreq(n, 1 / fs)
    r = f / fn
    h = (1 + 2j * zeta * r) / (1 - r ** 2 + 2j * zeta * r)
    return np.fft.irfft(np.fft.rfft(a_base) * h, n)


def asd_estimado(x, fs, nseg=4096):
    """ASD unilateral (g²/Hz) por el método de Welch con ventana de Hann
    y solape del 50 %."""
    w = np.hanning(nseg)
    paso = nseg // 2
    trozos = [x[i:i + nseg] for i in range(0, len(x) - nseg + 1, paso)]
    esc = fs * (w ** 2).sum()
    p = np.mean([np.abs(np.fft.rfft(w * t)) ** 2 for t in trozos],
                axis=0)
    p = 2 * p / esc
    p[0] /= 2
    return np.fft.rfftfreq(nseg, 1 / fs), p


def frecuencia_propia(x_base, x_resp, fs, nseg=8192, fmin=20.0,
                      fmax=2000.0):
    """Frecuencia (Hz) del pico de la transmisibilidad estimada
    |H|² = ASD_resp/ASD_base: lo que hace una prueba de firma."""
    f, pb = asd_estimado(x_base, fs, nseg)
    _, pr = asd_estimado(x_resp, fs, nseg)
    m = (f >= fmin) & (f <= fmax)
    k = np.argmax(pr[m] / pb[m])
    return float(f[m][k])


# ------------------------------------------------ pruebas sin fallos
def fiabilidad_demostrada(n, confianza):
    """Cota inferior de la fiabilidad tras n pruebas sin fallo, con la
    confianza dada: R = (1 − C)^(1/n)."""
    return (1 - confianza) ** (1 / n)


def pruebas_necesarias(fiabilidad, confianza):
    """Número mínimo de pruebas sin fallo para demostrar R con
    confianza C: n = ln(1 − C)/ln R, redondeado hacia arriba."""
    return math.ceil(math.log(1 - confianza) / math.log(fiabilidad))


# ------------------------------------------------ sala limpia
def iso14644(clase, d_um):
    """Concentración máxima (partículas/m³) de tamaño ≥ d_um µm en una
    sala de la clase ISO dada: 10ᴺ·(0,1/D)^2,08."""
    return 10 ** clase * (0.1 / d_um) ** 2.08


# ------------------------------------------------ vacío térmico
def tau_radiativa(masa_kg, c_j_kgk, eps, area_m2, t_k):
    """Constante de tiempo (s) de un cuerpo que solo intercambia calor
    por radiación con un entorno cercano a su temperatura t_k: se
    linealiza εσA(T⁴ − T_e⁴) ≈ 4εσAT³·ΔT y τ = m·c/(4εσAT³)."""
    return masa_kg * c_j_kgk / (4 * eps * SIGMA_SB * area_m2 * t_k ** 3)


def tiempo_hasta(delta0, delta_fin, tau):
    """Tiempo (s) para que una diferencia de temperatura baje de delta0
    a delta_fin con decaimiento exponencial de constante tau."""
    return tau * math.log(delta0 / delta_fin)


def perfil_tvac(t_s, t_cal_c, t_frio_c, meseta_h, rampa_c_min,
                n_ciclos, t_amb_c=20.0):
    """Temperatura (°C) del entorno (la camisa de la cámara) en t_s:
    sale de t_amb, y repite n_ciclos de rampa → meseta caliente → rampa
    → meseta fría, con rampas de rampa_c_min °C/min; al final vuelve a
    t_amb. Devuelve un array del tamaño de t_s."""
    tramos = [(t_amb_c, 0.0)]          # (temperatura objetivo, meseta)
    for _ in range(n_ciclos):
        tramos += [(t_cal_c, meseta_h * 3600),
                   (t_frio_c, meseta_h * 3600)]
    tramos.append((t_amb_c, 0.0))
    ts, temps = [0.0], [t_amb_c]
    for objetivo, meseta in tramos[1:]:
        dur = abs(objetivo - temps[-1]) / (rampa_c_min / 60.0)
        ts.append(ts[-1] + dur)
        temps.append(objetivo)
        if meseta:
            ts.append(ts[-1] + meseta)
            temps.append(objetivo)
    return np.interp(t_s, ts, temps), ts[-1]


def simular_tvac(t_s, t_entorno_c, masa_kg, c_j_kgk, eps, area_m2,
                 q_interno_w=0.0, t0_c=20.0):
    """Temperatura (°C) de un satélite de un nodo que intercambia calor
    solo por radiación con la camisa: m·c·dT/dt = εσA(T_e⁴ − T⁴) + Q.
    Euler explícito con el paso de t_s (debe ser ≪ τ)."""
    t = np.empty_like(t_s, dtype=float)
    t[0] = t0_c
    k = eps * SIGMA_SB * area_m2
    for i in range(1, len(t_s)):
        dt = t_s[i] - t_s[i - 1]
        tk, tek = t[i - 1] + 273.15, t_entorno_c[i - 1] + 273.15
        t[i] = t[i - 1] + dt * (k * (tek ** 4 - tk ** 4)
                                + q_interno_w) / (masa_kg * c_j_kgk)
    return t
