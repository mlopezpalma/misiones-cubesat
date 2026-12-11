"""Ejercicios paramétricos del capítulo 1. Cada función recibe el
generador del estudiante y devuelve (enunciado, solución) en Markdown.
Las soluciones se calculan aquí, con la biblioteca del libro."""
from ejercicios.comun import elegir, redondo
from misiones import cubesat as C
from misiones.estadistica import wald, wilson
from misiones.formato import con, es, pc


def densidad(rng):
    f = C.FORMATOS[elegir(rng, ["1U", "2U", "3U", "6U", "12U"])]
    m = redondo(rng, 0.5 * f.masa_max_kg, f.masa_max_kg, 0.05)
    rho = m / f.volumen_l
    enun = (f"Un CubeSat {f.nombre} de la CDS Rev. 14.1 pesa "
            f"{con(m, 'kg', 2)}. a) Calcula el volumen de su "
            f"envolvente ({es(f.x_mm, 1)} × {es(f.y_mm, 1)} × "
            f"{es(f.z_mm, 1)} mm) "
            "en litros. b) Calcula su densidad media. c) ¿Qué "
            "fracción de su masa máxima típica usa?")
    sol = (f"a) {con(f.volumen_l, 'L', 3)}. b) "
           f"{con(rho, 'kg/L', 3)}. c) {pc(m / f.masa_max_kg, 1)} "
           f"de {con(f.masa_max_kg, 'kg', 2)}.")
    return enun, sol


def celula(rng):
    th = redondo(rng, 0, 80, 5)
    eta = redondo(rng, 0.26, 0.30, 0.005)
    p = C.potencia_celula(eta=eta, theta_deg=th)
    enun = (f"Una célula de {es(C.CELULA_AREA_M2 * 1e4, 2)} cm² y "
            f"eficiencia {pc(eta, 1)} recibe la luz del Sol "
            f"({es(C.S_SOL, 1)} W/m²) con un ángulo de {th:g}° "
            "respecto a su normal. a) ¿Qué potencia entrega? b) ¿A "
            "qué ángulo entregaría la mitad que a 0°?")
    sol = (f"a) P = S·η·A·cos θ = {con(p, 'W', 3)}. b) A 60°, "
           "porque cos 60° = 0,5, sea cual sea la eficiencia.")
    return enun, sol


def intervalo(rng):
    n = int(rng.integers(3, 31))
    k = int(rng.integers(0, n + 1))
    lo, hi = wilson(k, n)
    wl, wh = wald(k, n)
    enun = (f"Un programa ha puesto en órbita {n} CubeSats y {k} "
            "cumplieron su misión. a) Estima la tasa de éxito. "
            "b) Calcula su intervalo de Wilson del 95 %. c) Calcula "
            "el intervalo de Wald (p ± 1,96·√(p(1−p)/n)) y explica "
            "cuál de los dos usarías.")
    sol = (f"a) {pc(k / n, 1)}. b) de {pc(lo, 1)} a {pc(hi, 1)}. "
           f"c) de {pc(wl, 1)} a {pc(wh, 1)}. Wilson: con n pequeño "
           "o p cerca de 0 o 1, Wald se sale de [0, 1] o se anula.")
    return enun, sol


def eclipse(rng):
    h = redondo(rng, 350, 900, 25)
    fe = C.caida_eclipse(h)
    f = C.FORMATOS["1U"]
    n, p = C.potencia_volteo(f, C.potencia_celula())
    enun = (f"Un 1U con {n} células de la hoja de datos del capítulo "
            f"(dos por cara) gira al azar en una órbita circular de "
            f"{h:g} km con el Sol en el plano de la órbita (β = 0). "
            "a) ¿Qué fracción de la órbita pasa en sombra? b) ¿Qué "
            "potencia media da a lo largo de la órbita?")
    sol = (f"a) arcsen(R/(R + h))/π con R = {es(C.R_T, 3)} km: "
           f"{pc(fe, 1)}. b) {con(p, 'W', 2)} en luz (n·P/4) × "
           f"(1 − {pc(fe, 1)}) = {con(p * (1 - fe), 'W', 2)}.")
    return enun, sol


EJERCICIOS = [densidad, celula, intervalo, eclipse]
