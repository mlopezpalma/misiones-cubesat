"""Ejercicios paramétricos del capítulo 8. Cada función recibe el
generador del estudiante y devuelve (enunciado, solución) en Markdown.
Las soluciones se calculan aquí, con la biblioteca del libro."""
import math

from ejercicios.comun import redondo
from misiones import lanzamiento as L
from misiones.formato import con, es
from misiones.orbita import MU, R_T


def grms_perfil(rng):
    f1 = redondo(rng, 20, 30, 5)
    f2 = redondo(rng, 60, 150, 10)
    f3 = redondo(rng, 500, 1000, 100)
    meseta = redondo(rng, 0.04, 0.20, 0.01)
    s = redondo(rng, 3, 6, 3)
    a1 = meseta / 10 ** (s / 10 * math.log2(f2 / f1))
    a4 = meseta / 10 ** (s / 10 * math.log2(2000 / f3))
    p = [(f1, a1), (f2, meseta), (f3, meseta), (2000, a4)]
    g = L.grms(p)
    enun = (f"Un perfil de vibración aleatoria sube a +{s:g} dB/oct "
            f"desde {f1:g} Hz hasta {f2:g} Hz, tiene una meseta de "
            f"{es(meseta, 2)} g²/Hz hasta {f3:g} Hz y baja a −{s:g} "
            "dB/oct hasta 2000 Hz. a) Calcula la ASD en los extremos. "
            "b) Calcula su valor eficaz en g. c) ¿Cuánto daría si "
            "toda la banda de f1 a 2000 Hz estuviera a la meseta?")
    sol = (f"a) {es(a1, 4)} g²/Hz a {f1:g} Hz y {es(a4, 4)} g²/Hz a "
           f"2000 Hz. b) {con(g, 'g', 2)} (integral exacta por "
           "tramos en log-log). c) "
           f"{con(math.sqrt(meseta * (2000 - f1)), 'g', 2)}: las "
           "pendientes quitan mucha energía.")
    return enun, sol


def miles_modo(rng):
    fn = redondo(rng, 60, 700, 10)
    q = redondo(rng, 5, 30, 5)
    m = redondo(rng, 0.05, 0.50, 0.05)
    g = L.miles(fn, q, 0.16)
    enun = (f"Un equipo de {con(m, 'kg', 2)} tiene un modo de {fn:g} Hz "
            f"con Q = {q:g} y se ensaya con el perfil de calificación de "
            "GEVS (meseta de 0,16 g²/Hz entre 50 y 800 Hz). a) Calcula "
            "su respuesta eficaz con la ecuación de Miles. b) ¿Qué "
            "aceleración de 3σ y qué fuerza de 3σ transmite a sus "
            "soportes? c) ¿Qué fuerza de diseño a rotura resulta con "
            "el factor de seguridad de 1,8?")
    f3 = 3 * g * m * L.G0
    sol = (f"a) √(π/2·fn·Q·ASD) = {con(g, 'g', 2)}. b) "
           f"{con(3 * g, 'g', 1)} y {con(f3, 'N', 1)}. c) "
           f"{con(1.8 * f3, 'N', 1)}.")
    return enun, sol


def separacion(rng):
    h = redondo(rng, 400, 600, 50)
    dv = redondo(rng, 0.5, 2.0, 0.1)
    tmin = redondo(rng, 15, 60, 5)
    n = math.sqrt(MU * 1e9 / ((R_T + h) * 1e3) ** 3)
    x, y = L.cw(0.0, dv, n, tmin * 60)
    enun = (f"Un CubeSat sale del dispensador a {con(dv, 'm/s', 1)} "
            "hacia delante, en la dirección del movimiento, desde una "
            f"órbita circular de {h:g} km. a) Calcula el movimiento "
            "medio n. b) Con las ecuaciones de Clohessy-Wiltshire, "
            f"¿dónde está respecto al lanzador {tmin:g} min después? "
            "c) ¿Cuánto se habría separado si siguiera en línea recta?")
    sol = (f"a) n = √(μ/a³) = {es(n * 1e3, 4)}·10⁻³ rad/s. b) "
           f"Radial {con(x, 'm', 0)} (más alto) y a lo largo de la "
           f"órbita {con(y, 'm', 0)} (negativo: se queda atrás). c) "
           f"{con(dv * tmin * 60, 'm', 0)}.")
    return enun, sol


EJERCICIOS = [grms_perfil, miles_modo, separacion]
