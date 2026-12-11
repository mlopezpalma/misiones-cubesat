"""Ejercicios paramétricos del capítulo 7. Cada función recibe el
generador del estudiante y devuelve (enunciado, solución) en Markdown.
Las soluciones se calculan aquí, con la biblioteca del libro."""
import math

from ejercicios.comun import elegir, redondo
from misiones import atmosfera as A
from misiones import entorno as E
from misiones.formato import con, es
from misiones.orbita import R_T, periodo


def _sci(x):
    e = int(math.floor(math.log10(abs(x))))
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{es(x / 10 ** e, 2)}·10{sup}"


def oxigeno(rng):
    h = redondo(rng, 300, 600, 25)
    esc = elegir(rng, ["bajo", "medio", "alto"])
    esp = redondo(rng, 10, 100, 5)
    n = float(A.oxigeno(h, esc))
    v = E.velocidad_orbital(h)
    fl = n * v * E.ANIO_S
    er = E.erosion_um(fl)
    enun = (f"A {h:g} km, la densidad de oxígeno atómico es {_sci(n)} "
            "átomos/m³. a) Calcula la velocidad orbital y el flujo "
            "sobre una cara que mira siempre hacia delante. b) ¿Qué "
            "fluencia recibe en un año y cuánto Kapton H erosiona "
            "(3,0·10⁻²⁴ cm³/átomo)? c) ¿Cuánto dura una lámina de "
            f"{esp:g} µm?")
    sol = (f"a) v = {con(v / 1e3, 'km/s', 3)}; flujo = n·v = "
           f"{_sci(n * v * 1e-4)} átomos/(cm²·s). b) {_sci(fl * 1e-4)} "
           f"átomos/cm²; {con(er, 'µm', 2)} al año. c) "
           f"{con(esp / er, 'años', 2)}.")
    return enun, sol


def ciclos(rng):
    h = redondo(rng, 350, 800, 25)
    anios = redondo(rng, 1, 5, 0.5)
    t = periodo(R_T + h)
    n = E.ciclos_termicos(h, anios)
    enun = (f"Un CubeSat vuela {es(anios, 1)} años en una órbita "
            f"circular de {h:g} km con eclipse en cada vuelta. a) "
            "Calcula su periodo. b) ¿Cuántos ciclos térmicos sufre? "
            "c) Si la soldadura de un componente está calificada para "
            "5000 ciclos, ¿qué factor de margen tiene?")
    sol = (f"a) T = {con(t / 60, 'min', 2)}. b) {es(n, 0)} ciclos. "
           f"c) {es(5000 / n, 2)}; si es menor que 1, no basta.")
    return enun, sol


def poisson(rng):
    k = int(rng.integers(0, 15))
    dias = int(redondo(rng, 30, 400, 10))
    est, lo, hi = E.poisson_garwood(k, dias)
    enun = (f"La memoria del ordenador de a bordo ha registrado {k} "
            f"errores de un bit en {dias} días. a) Estima la tasa por "
            "día y por año. b) Calcula su intervalo del 95 % con el "
            "método exacto de Poisson (Garwood). c) ¿Por qué no "
            "sirve decir que la tasa es cero si k = 0?")
    sol = (f"a) {es(est, 4)} por día, {es(est * 365.25, 2)} al año. "
           f"b) de {es(lo * 365.25, 2)} a {es(hi * 365.25, 2)} al "
           "año. c) Con cero sucesos, el límite superior no es cero: "
           f"con {dias} días es {es(hi * 365.25, 2)} al año.")
    return enun, sol


EJERCICIOS = [oxigeno, ciclos, poisson]
