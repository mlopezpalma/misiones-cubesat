"""Ejercicios paramétricos del capítulo 14 (computador de a bordo).
Cada función recibe el generador del estudiante y devuelve
(enunciado, solución). Las soluciones se calculan con
misiones.computador."""
import math

from ejercicios.comun import elegir, redondo
from misiones import computador as C
from misiones.formato import es


def _sci(x, dec=2):
    e = int(math.floor(math.log10(abs(x))))
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{es(x / 10 ** e, dec)}·10{sup}"


def secded(rng):
    datos = [int(b) for b in rng.integers(0, 2, 8)]
    cw = C.secded_codificar(datos)
    pos = int(rng.integers(0, len(cw)))
    mal = list(cw)
    mal[pos] ^= 1
    _, estado = C.secded_decodificar(mal)
    enun = (f"El byte {''.join(map(str, datos))} se guarda con el código "
            "SECDED del libro (Hamming con paridad en las posiciones 1, 2, "
            "4 y 8, y un bit de paridad global al final). a) ¿Cuántos "
            "bits ocupa? b) Escribe la palabra código. c) Si se invierte "
            f"el bit {pos + 1} (contando desde 1), ¿qué síndrome da y qué "
            "hace el decodificador?")
    sol = (f"a) 13 bits. b) {''.join(map(str, cw))}. c) Estado "
           f"«{estado}»: "
           + ("el síndrome es 0 y falla la paridad global: el error "
              "estaba en el bit global." if pos == 12 else
              f"el síndrome vale {pos + 1}, la posición del bit "
              "invertido, y la paridad global falla: se corrige."))
    return enun, sol


def depuracion(rng):
    kb = elegir(rng, [128, 256, 520, 1024])
    lam = elegir(rng, [1e-8, 1e-7, 1e-6])
    t_h = elegir(rng, [1, 6, 24, 24 * 7])
    n = kb * 1024 * 8 // 32
    e = C.errores_no_corregibles_anio(n, 39, lam, t_h / 24)
    enun = (f"Una SRAM de {kb} KB con palabras de 32 bits protegidas con "
            f"SECDED (39 bits) sufre {_sci(lam, 0)} inversiones por bit y "
            f"día (hipótesis). Se depura cada {t_h:g} h. a) ¿Cuántas "
            "palabras tiene? b) ¿Cuántas inversiones hay al día? c) "
            "¿Cuántos errores dobles por año, con p ≈ (nλT)²/2?")
    sol = (f"a) {es(n, 0)}. b) {es(n * 39 * lam, 3)}. c) "
           f"{_sci(e)} por año.")
    return enun, sol


def bus(rng):
    n = int(redondo(rng, 2, 24, 2))
    f = elegir(rng, [100e3, 400e3, 1e6])
    fs = elegir(rng, [1e6, 4e6, 10e6])
    b = C.i2c_bits_lectura(n)
    enun = (f"Lees {n} bytes de un registro de un sensor. a) ¿Cuántos "
            f"bits de reloj necesita la lectura por I2C a {f / 1e3:g} kHz "
            "(arranque, dirección, registro, arranque repetido, "
            "dirección, datos y parada; 9 bits por byte)? b) ¿Cuánto "
            f"tarda? c) ¿Y por SPI a {fs / 1e6:g} MHz con un byte de "
            "cabecera?")
    sol = (f"a) {b} bits. b) {es(b / f * 1e6, 1)} μs. c) "
           f"{es(C.spi_tiempo(n, fs) * 1e6, 2)} μs.")
    return enun, sol


def tmr(rng):
    mtbf = redondo(rng, 1, 10, 0.5)
    t = redondo(rng, 0.1, 2.0, 0.1)
    rr = math.exp(-t / mtbf)
    enun = (f"Un ordenador tiene una fiabilidad R(t) = exp(−t/MTBF) con "
            f"MTBF = {es(mtbf, 1)} años. a) Calcula R a los {es(t, 1)} "
            "años. b) Calcula la de un sistema de tres con votación "
            "(2 de 3). c) ¿Hasta qué tiempo es mejor el TMR que uno "
            "solo?")
    sol = (f"a) {es(rr, 4)}. b) 3R² − 2R³ = {es(C.fiab_tmr(rr), 4)}. "
           f"c) Mientras R > 0,5: t < ln 2·MTBF = "
           f"{es(math.log(2) * mtbf, 2)} años.")
    return enun, sol


EJERCICIOS = [secded, depuracion, bus, tmr]
