"""Cargas útiles: cámara de observación de la Tierra (resolución,
difracción, radiometría y SNR, datos) y receptores de AIS y ADS-B.

Unidades SI salvo que el nombre diga otra cosa.

Fuentes e hipótesis (investigacion/fuentes-verificadas.md):
- Espectro solar aproximado por un cuerpo negro a la temperatura
  efectiva nominal del Sol, 5772 K (Resolución B3 de la UAI, 2015;
  Prša et al., 2016, AJ 152, 41), escalado a la irradiancia total de
  Kopp y Lean (2011), 1360,8 W/m² (misiones/cubesat.py). Es una
  HIPÓTESIS del libro: el espectro real tiene líneas de absorción y se
  aparta del cuerpo negro un 10 % o más en algunas bandas.
- Superficie lambertiana: L = ρ·E·cos θs/π. Transmisión atmosférica
  constante (hipótesis), sin radiancia de trayecto.
- Difracción: radio del disco de Airy 1,22·λ/D (apertura circular).
- AIS: Rec. ITU-R M.1371 (la -2, de 2006, leída; vigente la -6,
  02/2026): marco de 1 minuto con 2250 ranuras de 256 bits (26,7 ms)
  a 9600 bit/s, canales de 161,975 y 162,025 MHz. ADS-B: mensajes de
  120 µs (8 µs de preámbulo y 112 µs de datos), Informe ITU-R
  M.2413-0 (2017).
- Colisiones: ALOHA sin ranuras, probabilidad de éxito exp(−2G)
  (Abramson, 1970). Hipótesis: los emisores de una huella no se
  coordinan entre sí vistos desde el satélite.
"""
import math

import numpy as np

from misiones.cubesat import S_SOL
from misiones.orbita import MU, R_T

H_PLANCK = 6.62607015e-34       # J·s, exacta (SI 2019)
C_LUZ = 299792458.0             # m/s
K_B = 1.380649e-23              # J/K
T_SOL = 5772.0                  # K, nominal UAI 2015
R_SOL = 6.957e8                 # m, nominal UAI 2015
UA = 1.495978707e11             # m


# ------------------------------------------------------------ geometría
def gsd(h_km, pixel_um, focal_mm):
    """Distancia de muestreo en el suelo (m) en el nadir: h·p/f."""
    return h_km * 1e3 * pixel_um * 1e-6 / (focal_mm * 1e-3)


def focal_para(h_km, pixel_um, gsd_m):
    """Focal (mm) que da una GSD en el nadir."""
    return h_km * 1e3 * pixel_um * 1e-6 / gsd_m * 1e3


def franja(h_km, n_pix, pixel_um, focal_mm):
    """Anchura de la franja (km) en aproximación de Tierra plana."""
    return n_pix * gsd(h_km, pixel_um, focal_mm) / 1e3


def airy_suelo(h_km, lam_um, diam_mm):
    """Radio del disco de Airy proyectado en el suelo (m):
    1,22·λ·h/D."""
    return 1.22 * lam_um * 1e-6 * h_km * 1e3 / (diam_mm * 1e-3)


def q_optica(lam_um, f_num, pixel_um):
    """Q = λ·F/p: 2 es el muestreo de Nyquist del corte de la óptica;
    Q < 1, el detector limita; Q > 2, la difracción limita."""
    return lam_um * f_num / pixel_um


def v_suelo(h_km):
    """Velocidad del punto subsatélite (m/s), Tierra sin rotación."""
    r = R_T + h_km
    return math.sqrt(MU / r) * R_T / r * 1e3


def t_integracion_max(h_km, gsd_m, fraccion=1.0):
    """Tiempo (s) en que la escena se mueve una fracción de píxel."""
    return fraccion * gsd_m / v_suelo(h_km)


# ---------------------------------------------------------- radiometría
def planck(lam_m, t=T_SOL):
    """Radiancia espectral de un cuerpo negro (W/(m²·sr·m))."""
    a = 2 * H_PLANCK * C_LUZ ** 2 / lam_m ** 5
    return a / np.expm1(H_PLANCK * C_LUZ / (lam_m * K_B * t))


def irradiancia_banda(lam1_um, lam2_um, n=400):
    """Irradiancia solar (W/m²) en la banda [λ1, λ2] a 1 UA: la del
    cuerpo negro de 5772 K escalada a S = 1360,8 W/m²."""
    lam = np.geomspace(lam1_um, lam2_um, n) * 1e-6
    total = 5.670374419e-8 * T_SOL ** 4    # σT⁴
    banda = np.pi * np.trapezoid(planck(lam), lam)
    return S_SOL * banda / total


def fotones_banda(lam1_um, lam2_um, n=400):
    """Flujo de fotones solares (fotones/(s·m²)) en la banda a 1 UA,
    con la misma escala que irradiancia_banda."""
    lam = np.geomspace(lam1_um, lam2_um, n) * 1e-6
    total = 5.670374419e-8 * T_SOL ** 4
    fot = np.pi * np.trapezoid(planck(lam) * lam / (H_PLANCK * C_LUZ),
                               lam)
    return S_SOL * fot / total


def electrones(rho, lam1_um, lam2_um, diam_mm, pixel_um, focal_mm,
               t_int_s, qe=0.5, tau_opt=0.8, tau_atm=0.8, zenit_deg=30):
    """Electrones por píxel de una escena lambertiana de reflectancia
    ρ: N = Φ·τ²ₐₜₘ·ρ·cos θs/π · A_ap · Ω_px · t · QE · τ_opt."""
    phi = fotones_banda(lam1_um, lam2_um)
    radiancia_fot = (tau_atm ** 2 * rho * phi
                     * math.cos(math.radians(zenit_deg)) / math.pi)
    a_ap = math.pi * (diam_mm * 1e-3) ** 2 / 4
    omega = (pixel_um / focal_mm * 1e-3) ** 2
    return radiancia_fot * a_ap * omega * t_int_s * qe * tau_opt


def snr(n_e, ruido_lectura_e=15.0, oscura_e=0.0):
    """SNR de un píxel: N/√(N + oscura + σ²_lectura) (ruido de
    disparo de Poisson más el del detector)."""
    return n_e / np.sqrt(n_e + oscura_e + ruido_lectura_e ** 2)


def bits_imagen(nx, ny, bits=12, bandas=1, compresion=1.0):
    """Tamaño de una imagen en bits."""
    return nx * ny * bits * bandas / compresion


# ------------------------------------------------- AIS y ADS-B
def radio_huella(h_km, el_min_deg=0.0):
    """Radio (km sobre la superficie) de la zona que ve el satélite con
    elevación ≥ ε: R·λ, con λ = 90° − ε − η y sen η = (R/r)·cos ε."""
    r = R_T + h_km
    e = math.radians(el_min_deg)
    eta = math.asin(R_T / r * math.cos(e))
    return R_T * (math.pi / 2 - e - eta)


def area_huella(h_km, el_min_deg=0.0):
    """Área del casquete esférico visible (km²): 2πR²(1 − cos λ)."""
    lam = radio_huella(h_km, el_min_deg) / R_T
    return 2 * math.pi * R_T ** 2 * (1 - math.cos(lam))


def aloha_exito(n_emisores, duracion_s, periodo_s):
    """Probabilidad de que un mensaje no choque (ALOHA sin ranuras):
    exp(−2G), con G = N·τ/T el tráfico ofrecido."""
    g = n_emisores * duracion_s / periodo_s
    return math.exp(-2 * g)


def deteccion_en_paso(p_exito, t_visible_s, periodo_s):
    """Probabilidad de recibir al menos un mensaje de un emisor durante
    t_visible: 1 − (1 − p)^(t/T)."""
    return 1 - (1 - p_exito) ** (t_visible_s / periodo_s)
