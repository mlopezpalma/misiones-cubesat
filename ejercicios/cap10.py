"""Ejercicios paramétricos del capítulo 10. Cada función recibe el
generador del estudiante y devuelve (enunciado, solución) en Markdown.
Las soluciones se calculan aquí, con la biblioteca del libro."""
import math

from ejercicios.comun import elegir, redondo
from misiones import energia as P
from misiones.formato import con, es, pc
from misiones.geometria import fraccion_eclipse
from misiones.orbita import R_T, periodo


def temperatura(rng):
    t = redondo(rng, -30, 110, 5)
    c = P.celula(t)
    b = P.celula()
    enun = (f"Una célula AZUR 3G30-Advanced (6x12) con vidrio da, a 28 °C "
            "y 1367 W/m², Vmp = 2400 mV e Imp = 1170 mA, con "
            "coeficientes de −6,7 mV/°C y +0,57 mA/°C. a) Calcula Vmp, "
            f"Imp y Pmp a {t:g} °C. b) ¿Qué porcentaje de potencia gana "
            "o pierde respecto a 28 °C? c) ¿Por qué la tensión baja al "
            "calentarse?")
    sol = (f"a) Vmp = {con(c.vmp, 'V', 3)}; Imp = {con(c.imp, 'A', 3)}; "
           f"Pmp = {con(c.pmp, 'W', 3)}. b) {pc(c.pmp / b.pmp - 1, 1)}. "
           "c) La corriente de saturación del diodo crece muy deprisa "
           "con la temperatura (como exp(−Eg/kT)), y para la misma "
           "corriente hace falta menos tensión.")
    return enun, sol


def eclipse_bateria(rng):
    h = redondo(rng, 400, 700, 25)
    beta = redondo(rng, 0, 60, 5)
    p = redondo(rng, 2.0, 8.0, 0.5)
    s, n = elegir(rng, [(2, 1), (2, 2), (3, 1), (4, 1)])
    bat = P.Bateria(s=s, p=n)
    t_orb = periodo(R_T + h)
    f = fraccion_eclipse(h, beta)
    e = p * f * t_orb / 3600 / 0.95
    enun = (f"Un CubeSat en órbita circular de {h:g} km con β = "
            f"{beta:g}° consume {con(p, 'W', 1)} durante el eclipse. Su "
            f"batería es {s}S{n}P de celdas LG MJ1 (3,35 Ah y 3,635 V "
            "cada una) y la descarga tiene un 95 % de rendimiento. a) "
            "¿Cuánto dura el eclipse? b) ¿Qué energía saca de la "
            "batería? c) ¿Qué profundidad de descarga supone?")
    sol = (f"a) T = {con(t_orb / 60, 'min', 1)}; fracción en sombra "
           f"{pc(f, 1)}: {con(f * t_orb / 60, 'min', 1)}. b) "
           f"{con(e, 'Wh', 2)}. c) De {con(bat.energia_wh, 'Wh', 1)}: "
           f"{pc(e / bat.energia_wh, 1)}.")
    return enun, sol


def potencia_sol(rng):
    h = redondo(rng, 400, 700, 25)
    p = redondo(rng, 2.0, 10.0, 0.5)
    eta_d = redondo(rng, 0.85, 0.95, 0.01)
    t_orb = periodo(R_T + h)
    f = fraccion_eclipse(h, 0.0)
    ts, te = (1 - f) * t_orb, f * t_orb
    ps = (p * ts + p * te / (eta_d * eta_d)) / ts
    enun = (f"Un satélite a {h:g} km, con β = 0, consume "
            f"{con(p, 'W', 1)} constantes. La energía que pasa por la "
            f"batería sufre un rendimiento de {es(eta_d, 2)} al cargar y "
            "otro igual al descargar; la que va directa de los paneles a "
            "la carga no tiene pérdidas. a) ¿Cuánto duran el día y la "
            "noche orbitales? b) ¿Qué potencia deben dar los paneles al "
            "sol? c) ¿Por qué es más que P/(1 − f)?")
    sol = (f"a) {con(ts / 60, 'min', 1)} al sol y {con(te / 60, 'min', 1)} "
           f"en sombra. b) P·(t_sol + t_ecl/η²)/t_sol = "
           f"{con(ps, 'W', 2)}. c) P/(1 − f) = {con(p / (1 - f), 'W', 2)} "
           "supone una batería sin pérdidas; la energía del eclipse "
           "pasa dos veces por ella.")
    return enun, sol


def ciclos(rng):
    h = redondo(rng, 350, 800, 25)
    anios = redondo(rng, 1, 5, 1)
    n = P.orbitas_por_anio(h) * anios
    enun = (f"Un CubeSat a {h:g} km debe funcionar {anios:g} años. a) "
            "¿Cuántos ciclos de carga y descarga hace su batería (uno "
            "por órbita)? b) La hoja de la LG MJ1 garantiza el 80 % de "
            "la capacidad tras 400 ciclos completos: ¿cuántos días "
            "duraría la misión con descargas completas? c) ¿Qué "
            "estrategia de diseño se deduce?")
    sol = (f"a) T = {con(periodo(R_T + h) / 60, 'min', 1)}: "
           f"{es(n, 0)} ciclos. b) "
           f"{con(400 / (n / anios) * 365.25, 'días', 0)}. c) Descargas "
           "poco profundas (una batería mucho mayor que la energía del "
           "eclipse), temperatura moderada y ensayos de ciclado "
           "propios en las condiciones de la misión.")
    return enun, sol


EJERCICIOS = [temperatura, eclipse_bateria, potencia_sol, ciclos]
