"""Comunicaciones: balance de enlace, ruido, modulaciones y Doppler.

Unidades: SI salvo que el nombre diga otra cosa (km, dB, dBW, dBi).

Fuentes y hipótesis (investigacion/fuentes-verificadas.md):
- Constante de Boltzmann k = 1,380649·10⁻²³ J/K, exacta desde la
  redefinición del SI de 2019; T₀ = 290 K, temperatura de referencia
  del factor de ruido (convenio IEEE).
- Pérdida de espacio libre (4πd/λ)² y ecuación de Friis: Friis (1946),
  Proc. IRE 34(5), 254-256.
- Probabilidades de error de BPSK coherente y FSK binaria no coherente
  con ruido blanco gaussiano: Proakis y Salehi, *Digital
  Communications*, 5.ª ed. (2008), cap. 4.
- Geometría del paso: Tierra esférica de radio ecuatorial WGS 84 y sin
  rotación (hipótesis del libro; ver misiones/geometria.py).
"""
import math

import numpy as np

from misiones.orbita import MU, R_T, distancia_oblicua  # noqa: F401

C_LUZ = 299792458.0          # m/s, exacta
K_B = 1.380649e-23           # J/K, exacta (SI 2019)
K_B_DB = 10 * math.log10(K_B)   # −228,6 dBW/(K·Hz)
T0 = 290.0                   # K, referencia del factor de ruido


def db(x):
    """Cociente de potencias en decibelios."""
    return 10 * np.log10(x)


def lineal(x_db):
    """Decibelios a cociente de potencias."""
    return 10 ** (np.asarray(x_db) / 10)


def longitud_onda(f_hz):
    return C_LUZ / f_hz


def perdida_espacio_libre(d_km, f_hz):
    """L = (4πd/λ)² en dB. No es una absorción: es el reparto de la
    potencia sobre una esfera de radio d, visto por una antena isótropa
    de área efectiva λ²/4π."""
    return 20 * np.log10(4 * math.pi * np.asarray(d_km) * 1e3
                         / longitud_onda(f_hz))


def ganancia_parabola(diam_m, f_hz, eficiencia=0.55):
    """G = η·(πD/λ)² en dBi (eficiencia de apertura η, hipótesis)."""
    lam = longitud_onda(f_hz)
    return db(eficiencia * (math.pi * diam_m / lam) ** 2)


def haz_parabola(diam_m, f_hz):
    """Anchura del haz a −3 dB (°), aproximación θ ≈ 70·λ/D."""
    return 70 * longitud_onda(f_hz) / diam_m


def area_efectiva(g_dbi, f_hz):
    """A_e = G·λ²/(4π) en m²."""
    return lineal(g_dbi) * longitud_onda(f_hz) ** 2 / (4 * math.pi)


def t_receptor(nf_db):
    """Temperatura de ruido equivalente de un receptor: (F − 1)·T₀."""
    return (lineal(nf_db) - 1) * T0


def t_sistema(t_ant, nf_db, perdida_linea_db=0.0, t_fis=T0):
    """Temperatura de ruido del sistema (K) en los bornes de la antena:
    T = T_ant + (L − 1)·T_fís + L·T_rx. La línea con pérdidas a T_fís
    añade ruido y además divide la señal: por eso el amplificador de
    bajo ruido va junto a la antena."""
    ll = lineal(perdida_linea_db)
    return t_ant + (ll - 1) * t_fis + ll * t_receptor(nf_db)


def g_sobre_t(g_dbi, t_sis_k):
    """Factor de mérito del receptor G/T en dB/K."""
    return g_dbi - db(t_sis_k)


def pire(p_w, g_dbi, perdida_tx_db=0.0):
    """PIRE (dBW) = P_tx + G_tx − pérdidas hasta la antena."""
    return db(p_w) + g_dbi - perdida_tx_db


def c_n0(pire_dbw, perdidas_db, gt_dbk):
    """C/N₀ en dB·Hz = PIRE − L + G/T − 10·log k."""
    return pire_dbw - perdidas_db + gt_dbk - K_B_DB


def eb_n0(cn0_dbhz, rb):
    """Eb/N₀ (dB) = C/N₀ − 10·log Rb."""
    return cn0_dbhz - db(rb)


def q(x):
    """Función Q de la gaussiana: probabilidad de superar x desvíos."""
    return 0.5 * math.erfc(x / math.sqrt(2))


def ber_bpsk(ebn0_db):
    """BPSK coherente (y QPSK por bit): Q(√(2·Eb/N₀))."""
    return q(math.sqrt(2 * float(lineal(ebn0_db))))


def ber_fsk_nc(ebn0_db):
    """FSK binaria ortogonal no coherente: ½·exp(−Eb/(2N₀))."""
    return 0.5 * math.exp(-float(lineal(ebn0_db)) / 2)


def ebn0_requerida(ber, modulacion="bpsk"):
    """Eb/N₀ (dB) que da una BER (bisección; la BER baja al subir)."""
    f = {"bpsk": ber_bpsk, "fsk_nc": ber_fsk_nc}[modulacion]
    lo, hi = -5.0, 30.0
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) > ber else (lo, m)
    return (lo + hi) / 2


def limite_shannon():
    """Eb/N₀ mínima con ancho de banda ilimitado: ln 2 → −1,59 dB."""
    return float(db(math.log(2)))


def capacidad(b_hz, snr):
    """Capacidad de Shannon C = B·log₂(1 + S/N), bit/s."""
    return b_hz * math.log2(1 + snr)


# --------------------------------------------------------- el balance
def balance(f_hz, p_tx_w, g_tx_dbi, h_km, el_deg, g_rx_dbi, t_sis_k, rb,
            ebn0_req_db, perd_tx_db=0.0, perd_atm_db=0.0,
            perd_pol_db=0.0, perd_apunt_db=0.0, perd_impl_db=0.0):
    """Balance de enlace completo. Devuelve un diccionario con todas las
    partidas (dB) y el margen = Eb/N₀ recibida − requerida − pérdidas
    de implementación."""
    d = float(distancia_oblicua(h_km, el_deg))
    lfs = float(perdida_espacio_libre(d, f_hz))
    p = float(pire(p_tx_w, g_tx_dbi, perd_tx_db))
    perd = lfs + perd_atm_db + perd_pol_db + perd_apunt_db
    gt = float(g_sobre_t(g_rx_dbi, t_sis_k))
    cn0 = float(c_n0(p, perd, gt))
    eb = float(eb_n0(cn0, rb))
    return {"d_km": d, "pire_dbw": p, "lfs_db": lfs,
            "perdidas_db": perd,
            "gt_dbk": gt, "cn0_dbhz": cn0, "ebn0_db": eb,
            "ebn0_req_db": ebn0_req_db, "impl_db": perd_impl_db,
            "margen_db": eb - ebn0_req_db - perd_impl_db}


# ------------------------------------------------ geometría y Doppler
def paso(h_km, el_max_deg, el_min_deg=0.0, n=2001):
    """Un paso de un satélite en órbita circular sobre una Tierra sin
    rotación. La estación está a un ángulo central λ_max del plano de la
    órbita; φ es el ángulo recorrido desde el punto de máxima
    aproximación: cos λ = cos λ_max · cos φ.

    Devuelve t (s, 0 en el máximo), elevación (°), distancia (km) y
    velocidad radial (km/s, positiva cuando se aleja)."""
    r = R_T + h_km
    nmov = math.sqrt(MU / r ** 3)
    e = math.radians(el_max_deg)
    eta = math.asin(R_T / r * math.cos(e))
    lam_max = math.pi / 2 - e - eta
    e0 = math.radians(el_min_deg)
    lam_min = math.pi / 2 - e0 - math.asin(R_T / r * math.cos(e0))
    phi_fin = math.acos(min(1.0, math.cos(lam_min) / math.cos(lam_max)))
    phi = np.linspace(-phi_fin, phi_fin, n)
    cl = math.cos(lam_max) * np.cos(phi)
    d = np.sqrt(r ** 2 + R_T ** 2 - 2 * r * R_T * cl)
    el = np.degrees(np.arcsin((r * cl - R_T) / d))
    vr = r * R_T * math.cos(lam_max) * np.sin(phi) * nmov / d
    return phi / nmov, el, d, vr


def doppler(f_hz, v_rad_kms):
    """Desplazamiento Doppler (Hz) de primer orden: −f·v_r/c (baja la
    frecuencia cuando el satélite se aleja)."""
    return -f_hz * np.asarray(v_rad_kms) * 1e3 / C_LUZ


def doppler_max(f_hz, h_km):
    """Cota del Doppler (Hz): f·v·cos ε_hor/c con el satélite en el
    horizonte de un paso cenital: v_r = v·R/r."""
    r = R_T + h_km
    v = math.sqrt(MU / r)
    return f_hz * v * R_T / r * 1e3 / C_LUZ


def volumen_paso(rb, t_util_s, eficiencia=1.0):
    """Datos útiles (bit) en un paso: Rb·t·eficiencia del protocolo."""
    return rb * t_util_s * eficiencia
