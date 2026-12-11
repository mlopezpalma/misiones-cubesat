"""Ejercicios paramétricos del capítulo 4 (mecánica orbital). Cada
función recibe el generador del estudiante y devuelve (enunciado,
solución) en Markdown. Las soluciones salen de misiones.orbita."""
import math

from ejercicios.comun import elegir, redondo
from misiones import orbita as O
from misiones.formato import con, es


def circular(rng):
    h = redondo(rng, 300, 1200, 10)
    a = O.R_T + h
    t = O.periodo(a)
    enun = (f"Un CubeSat está en una órbita circular de {h:g} km de "
            f"altitud (R = {es(O.R_T, 3)} km, μ = {es(O.MU, 4)} "
            "km³/s²). a) Calcula su periodo en minutos. b) Calcula su "
            "velocidad. c) ¿Cuántas vueltas da al día?")
    sol = (f"a) T = 2π√(a³/μ) con a = {es(a, 3)} km: "
           f"{con(t / 60, 'min', 2)}. b) v = √(μ/a) = "
           f"{con(O.velocidad_circular(a), 'km/s', 3)}. "
           f"c) {es(O.DIA_S / t, 2)} vueltas.")
    return enun, sol


def heliosincrona(rng):
    h = redondo(rng, 350, 900, 25)
    i = O.inclinacion_heliosincrona(h)
    enun = (f"Quieres una órbita circular heliosíncrona a {h:g} km. "
            f"Con J₂ = {es(O.J2 * 1e3, 5)}·10⁻³: a) ¿qué deriva "
            "nodal (°/día) necesitas? b) ¿Qué inclinación da esa "
            "deriva? c) ¿Por qué tiene que ser mayor de 90°?")
    sol = (f"a) La del Sol, {con(O.grados_por_dia(O.OMEGA_SOL), '°/día', 4)}"
           f" hacia el este. b) cos i = −dΩ/dt / (1,5·n·J₂·(R/a)²): "
           f"i = {con(math.degrees(i), '°', 2)}. c) El nodo solo "
           "avanza (dΩ/dt > 0) si cos i < 0: órbita retrógrada.")
    return enun, sol


def kepler(rng):
    e = redondo(rng, 0.02, 0.3, 0.01)
    m = redondo(rng, 20, 160, 5)
    ex = O.resolver_kepler(math.radians(m), e)
    nu = O.verdadera_de_excentrica(ex, e)
    enun = (f"Una órbita tiene excentricidad e = {es(e, 2)} y el "
            f"satélite tiene anomalía media M = {m:g}°. a) Resuelve la "
            "ecuación de Kepler M = E − e·sen E por Newton, empezando "
            "en E₀ = M. b) Calcula la anomalía verdadera. c) ¿Está el "
            "satélite por delante o por detrás de un satélite ficticio "
            "que se moviera a velocidad angular constante?")
    sol = (f"a) E = {con(math.degrees(ex), '°', 4)}. b) ν = "
           f"{con(math.degrees(nu), '°', 3)}. c) Por delante "
           f"(ν > M): entre el perigeo y el apogeo el satélite va "
           "más deprisa que la media.")
    return enun, sol


def nodal(rng):
    h = redondo(rng, 350, 800, 10)
    inc = elegir(rng, [28.5, 45.0, 51.6, 65.0, 75.0, 97.5])
    dw = O.grados_por_dia(O.tasas_j2(O.R_T + h, 0,
                                     math.radians(inc))[0])
    enun = (f"Un satélite está en una órbita circular de {h:g} km con "
            f"inclinación {es(inc, 1)}°. a) Calcula la deriva del nodo "
            "por J₂ en °/día. b) ¿Cuántos días tarda el plano en dar "
            "una vuelta completa respecto a las estrellas? c) ¿Y "
            "respecto al Sol?")
    rel = dw - O.grados_por_dia(O.OMEGA_SOL)
    sol = (f"a) {con(dw, '°/día', 3)}. b) 360/|dΩ/dt| = "
           f"{con(360 / abs(dw), 'días', 1)}. c) Respecto al Sol, que "
           "avanza 0,9856 °/día, la deriva relativa es "
           f"{con(rel, '°/día', 3)}: {con(360 / abs(rel), 'días', 1)}.")
    return enun, sol


EJERCICIOS = [circular, heliosincrona, kepler, nodal]
