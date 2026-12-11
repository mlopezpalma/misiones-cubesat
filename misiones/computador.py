"""Computador de a bordo: códigos de corrección de errores, efectos de
evento único con y sin depuración de memoria, redundancia triple y
tiempos de los buses internos.

Fuentes (investigacion/fuentes-verificadas.md):
- Hamming, R. W. (1950). «Error detecting and error correcting codes».
  Bell System Technical Journal 29(2), 147-160.
  doi:10.1002/j.1538-7305.1950.tb00463.x. Código de Hamming; con un bit
  de paridad global, SECDED (corrige uno y detecta dos).
- NXP, UM10204, I2C-bus specification and user manual, Rev. 7.0 (1 de
  octubre de 2021): 100 kbit/s (Sm), 400 kbit/s (Fm), 1 Mbit/s (Fm+);
  bytes de 8 bits con un bit de reconocimiento (ACK).
- Davis, R. I., Burns, A., Bril, R. J. y Lukkien, J. J. (2007). «CAN
  schedulability analysis: refuted, revisited and revised». Real-Time
  Systems 35(3), 239-272. doi:10.1007/s11241-007-9012-7: longitud
  máxima de una trama CAN con relleno de bits.
Las tasas de SEU que use un ejemplo son HIPÓTESIS, no datos medidos.
"""
import math

import numpy as np

# ---------------------------------------------------------------
# Hamming SECDED
# ---------------------------------------------------------------


def n_paridad(k):
    """Bits de paridad r de Hamming para k bits de datos: 2^r ≥ k+r+1."""
    r = 0
    while 2 ** r < k + r + 1:
        r += 1
    return r


def secded_codificar(datos):
    """Codifica una lista de bits (0/1). Devuelve la palabra código:
    posiciones 1..n de Hamming (paridad en potencias de dos) y, al
    final, el bit de paridad global."""
    k = len(datos)
    r = n_paridad(k)
    n = k + r
    c = [0] * (n + 1)                 # c[0] no se usa
    it = iter(datos)
    for pos in range(1, n + 1):
        if pos & (pos - 1):           # no es potencia de dos: dato
            c[pos] = next(it)
    for i in range(r):
        p = 1 << i
        c[p] = sum(c[j] for j in range(1, n + 1) if j & p) % 2
    glob = sum(c[1:]) % 2
    return c[1:] + [glob]


def secded_decodificar(palabra):
    """Devuelve (datos, estado) con estado «ok», «corregido» o
    «doble» (error doble detectado, datos no fiables)."""
    c = [0] + list(palabra[:-1])
    n = len(c) - 1
    sindrome = 0
    for j in range(1, n + 1):
        if c[j]:
            sindrome ^= j
    paridad = (sum(c[1:]) + palabra[-1]) % 2
    estado = "ok"
    if sindrome and paridad:          # error simple: se corrige
        c[sindrome] ^= 1
        estado = "corregido"
    elif sindrome and not paridad:    # dos errores: se detecta
        estado = "doble"
    elif paridad:                     # error en el bit global
        estado = "corregido"
    datos = [c[j] for j in range(1, n + 1) if j & (j - 1)]
    return datos, estado


# ---------------------------------------------------------------
# SEU, depuración (scrubbing) y redundancia
# ---------------------------------------------------------------


def p_doble(bits_palabra, tasa_bit_dia, t_dias):
    """Probabilidad de que una palabra acumule dos o más inversiones en
    t días (Poisson): 1 − e^(−x)(1 + x), x = n·λ·t."""
    x = bits_palabra * tasa_bit_dia * t_dias
    if x < 1e-3:                      # serie: evita la cancelación
        return x * x / 2 - x ** 3 / 3 + x ** 4 / 8
    return 1 - math.exp(-x) * (1 + x)


def errores_no_corregibles_anio(n_palabras, bits_palabra, tasa_bit_dia,
                                t_scrub_dias):
    """Palabras con error doble por año si cada t_scrub días se lee y
    corrige toda la memoria (cada intervalo empieza limpio)."""
    p = p_doble(bits_palabra, tasa_bit_dia, t_scrub_dias)
    return n_palabras * p * 365.25 / t_scrub_dias


def montecarlo_dobles(n_palabras, bits_palabra, tasa_bit_dia,
                      t_scrub_dias, dias, semilla=2026):
    """Simula inversiones de Poisson en cada intervalo de depuración y
    cuenta palabras con dos o más. Devuelve el total en `dias`."""
    rng = np.random.default_rng(semilla)
    n_int = int(round(dias / t_scrub_dias))
    lam = bits_palabra * tasa_bit_dia * t_scrub_dias
    total = 0
    for _ in range(n_int):
        total += int((rng.poisson(lam, n_palabras) >= 2).sum())
    return total


def votar(a, b, c):
    """Votación por mayoría bit a bit de tres enteros."""
    return (a & b) | (a & c) | (b & c)


def fiab_tmr(r):
    """Fiabilidad de un sistema 2 de 3 con votador perfecto."""
    return 3 * r ** 2 - 2 * r ** 3


# ---------------------------------------------------------------
# Buses: bits y tiempos
# ---------------------------------------------------------------


def i2c_bits_lectura(n_bytes):
    """Lectura de n bytes de un registro: S, dirección+W, registro,
    Sr, dirección+R, n datos y P. Cada byte lleva su ACK (9 bits)."""
    return 1 + 9 + 9 + 1 + 9 + 9 * n_bytes + 1


def i2c_tiempo(n_bytes, f_hz):
    return i2c_bits_lectura(n_bytes) / f_hz


def spi_tiempo(n_bytes, f_hz, cabecera=1):
    """Una transacción SPI: cabecera (registro) más n bytes."""
    return 8 * (cabecera + n_bytes) / f_hz


def uart_tiempo(n_bytes, baudios, bits_trama=10):
    """8N1: arranque, 8 datos y parada = 10 bits por byte."""
    return n_bytes * bits_trama / baudios


def can_bits_max(n_bytes, extendido=False):
    """Bits de una trama CAN clásica en el peor caso de relleno
    (Davis et al., 2007): g + 8s + 13 + ⌊(g + 8s − 1)/4⌋, con g = 34
    (identificador de 11 bits) o 54 (de 29 bits)."""
    g = 54 if extendido else 34
    return g + 8 * n_bytes + 13 + (g + 8 * n_bytes - 1) // 4


def can_tiempo(n_bytes, f_bits, extendido=False):
    return can_bits_max(n_bytes, extendido) / f_bits
