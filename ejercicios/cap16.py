"""Ejercicios paramétricos del capítulo 16 (el enlace). Cada función
recibe el generador del estudiante y devuelve (enunciado, solución)."""
import math

from ejercicios.comun import elegir, redondo
from misiones import enlace as E
from misiones.formato import con, es


def espacio_libre(rng):
    h = redondo(rng, 400, 800, 25)
    el = redondo(rng, 5, 60, 5)
    f = elegir(rng, [145.9e6, 437.0e6, 2250.0e6])
    p = redondo(rng, 0.5, 2.0, 0.1)
    g = elegir(rng, [12.0, 14.0, 16.0])
    d = float(E.distancia_oblicua(h, el))
    lfs = float(E.perdida_espacio_libre(d, f))
    prx = 10 * math.log10(p) - lfs + g
    enun = (f"Un CubeSat a {h:g} km de altitud transmite {con(p, 'W', 1)}"
            f" a {es(f / 1e6, 1)} MHz con una antena de 0 dBi. La "
            f"estación lo ve a {el:g}° de elevación con una antena de "
            f"{g:g} dBi. a) Calcula la distancia oblicua (R = "
            f"{es(E.R_T, 3)} km). b) Calcula la pérdida de espacio "
            "libre. c) Calcula la potencia recibida en dBW, sin otras "
            "pérdidas.")
    sol = (f"a) {con(d, 'km', 1)}. b) 20·log(4πd/λ) = "
           f"{con(lfs, 'dB', 2)}. c) {con(prx, 'dBW', 2)}.")
    return enun, sol


def temperatura(rng):
    ta = redondo(rng, 50, 400, 25)
    nf = redondo(rng, 0.5, 3.0, 0.5)
    lc = redondo(rng, 0.5, 3.0, 0.5)
    g = redondo(rng, 10, 35, 1)
    t1 = float(E.t_sistema(ta, nf, lc))
    t2 = ta + float(E.t_receptor(nf)) + (float(E.lineal(lc)) - 1) \
        * E.T0 / float(E.lineal(25.0))
    enun = (f"Una antena de {g:g} dBi tiene una temperatura de antena "
            f"de {ta:g} K. El receptor tiene un factor de ruido de "
            f"{es(nf, 1)} dB y lo une a la antena un cable de "
            f"{es(lc, 1)} dB de pérdida a 290 K. a) Calcula la "
            "temperatura del sistema con el cable antes del receptor. "
            "b) Repite con un amplificador de bajo ruido del mismo "
            "factor de ruido y 25 dB de ganancia junto a la antena, "
            "y el cable detrás. c) Calcula G/T en los dos casos.")
    sol = (f"a) T = {es(ta, 0)} + (L − 1)·290 + L·(F − 1)·290 = "
           f"{con(t1, 'K', 1)}. b) {con(t2, 'K', 1)}. c) "
           f"{con(g - 10 * math.log10(t1), 'dB/K', 2)} y "
           f"{con(g - 10 * math.log10(t2), 'dB/K', 2)}.")
    return enun, sol


def efecto_doppler(rng):
    h = redondo(rng, 350, 900, 25)
    f = elegir(rng, [145.9e6, 437.0e6, 2250.0e6, 8200.0e6])
    r = E.R_T + h
    v = math.sqrt(E.MU / r)
    fd = E.doppler_max(f, h)
    enun = (f"Un satélite en órbita circular a {h:g} km transmite a "
            f"{es(f / 1e6, 1)} MHz. a) Calcula su velocidad orbital. "
            "b) Calcula la velocidad radial máxima vista desde una "
            "estación por la que pasa por el cenit (Tierra sin "
            "rotación). c) Calcula el desplazamiento Doppler máximo.")
    sol = (f"a) √(μ/r) = {con(v, 'km/s', 3)}. b) v·R/r = "
           f"{con(v * E.R_T / r, 'km/s', 3)}, en el horizonte. c) "
           f"±{con(fd / 1e3, 'kHz', 2)}.")
    return enun, sol


def tasa_maxima(rng):
    m = redondo(rng, 4, 15, 0.5)
    rb = elegir(rng, [9600, 19200, 100e3, 1e6])
    mmin = elegir(rng, [3.0, 6.0])
    rbm = rb * 10 ** ((m - mmin) / 10)
    enun = (f"Un enlace tiene un margen de {es(m, 1)} dB a "
            f"{es(rb, 0)} bit/s. a) ¿A qué tasa binaria máxima se puede "
            f"transmitir con {es(mmin, 0)} dB de margen, sin cambiar "
            "nada más? b) ¿Por qué el margen baja 3 dB al doblar la "
            "tasa?")
    sol = (f"a) Rb multiplicada por 10 elevado a (M − Mmín)/10 = "
           f"{es(rbm, 0)} bit/s. b) Porque "
           "Eb/N₀ = (C/N₀)/Rb: con la misma potencia, cada bit dura la "
           "mitad y lleva la mitad de energía.")
    return enun, sol


EJERCICIOS = [espacio_libre, temperatura, efecto_doppler, tasa_maxima]
