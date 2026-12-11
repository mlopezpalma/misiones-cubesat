"""Ejercicios paramétricos del capítulo 6. Cada función recibe el
generador del estudiante y devuelve (enunciado, solución) en Markdown.
Las soluciones se calculan aquí, con la biblioteca del libro."""
import math

from ejercicios.comun import redondo
from misiones import geometria as G
from misiones import orbita as O
from misiones.formato import con, es, pc


def visibilidad(rng):
    h = redondo(rng, 350, 900, 25)
    el = redondo(rng, 0, 25, 5)
    eta = G.angulo_nadir(h, el)
    lam = G.angulo_central(h, el)
    rho = O.distancia_oblicua(h, el)
    t = G.duracion_paso(h, el, 90)
    enun = (f"Un CubeSat está en una órbita circular de {h:g} km. La "
            f"estación terrena solo lo ve por encima de {el:g}° de "
            "elevación. a) Calcula el ángulo de nadir η y el ángulo "
            "central λ del círculo de visibilidad. b) ¿A qué distancia "
            "está el satélite cuando aparece? c) ¿Cuánto dura el paso "
            "más largo posible, sin tener en cuenta la rotación de la "
            "Tierra?")
    sol = (f"a) sen η = (R/r)·cos ε → η = {es(eta, 2)}°; "
           f"λ = 90° − ε − η = {es(lam, 2)}°. b) {con(rho, 'km', 0)}. "
           f"c) 2λ/n con T = {con(O.periodo(O.R_T + h) / 60, 'min', 2)}: "
           f"{con(t / 60, 'min', 2)}.")
    return enun, sol


def paso_no_cenital(rng):
    h = redondo(rng, 400, 800, 50)
    em = redondo(rng, 15, 70, 5)
    t90 = G.duracion_paso(h, 10, 90)
    t = G.duracion_paso(h, 10, em)
    enun = (f"Desde tu estación (elevación mínima 10°), un satélite a "
            f"{h:g} km pasa con una elevación máxima de {em:g}°. "
            "a) ¿A qué ángulo central de la estación pasa la traza? "
            "b) ¿Cuánto dura el paso? c) ¿Qué fracción es del paso "
            "cenital?")
    sol = (f"a) λ mín = {es(G.angulo_central(h, em), 2)}° (el de la "
           f"elevación máxima). b) T = (2/n)·arccos(cos λmáx/cos λmín) "
           f"con λmáx = {es(G.angulo_central(h, 10), 2)}°: "
           f"{con(t / 60, 'min', 2)}. c) {pc(t / t90, 1)} de "
           f"{con(t90 / 60, 'min', 2)}.")
    return enun, sol


def eclipse_beta(rng):
    h = redondo(rng, 350, 900, 25)
    b = redondo(rng, 0, 75, 5)
    f = G.fraccion_eclipse(h, b)
    t = O.periodo(O.R_T + h) / 60
    enun = (f"Una órbita circular de {h:g} km tiene un ángulo beta de "
            f"{b:g}°. a) ¿Cuál es el ángulo beta crítico por encima "
            "del cual no hay eclipse? b) ¿Qué fracción de la órbita "
            "pasa en sombra (sombra cilíndrica)? c) ¿Cuántos minutos "
            "dura el eclipse?")
    sol = (f"a) β* = arcsen(R/r) = {es(G.beta_critico(h), 2)}°. "
           f"b) {pc(f, 1)}" + (" (no hay eclipse: |β| > β*)" if f == 0
                              else "") +
           f". c) {con(f * t, 'min', 1)} de un periodo de "
           f"{con(t, 'min', 1)}.")
    return enun, sol


def franja_camara(rng):
    h = redondo(rng, 400, 700, 25)
    gsd = redondo(rng, 10, 60, 5)
    npx = int(rng.choice([1024, 2048, 4096]))
    ancho = gsd * npx / 1000
    eta = math.degrees(math.atan(ancho / 2 / h))
    i = O.inclinacion_heliosincrona(h)
    sep = O.deriva_traza_km(h, i)
    enun = (f"Una cámara a {h:g} km, apuntando al nadir, tiene "
            f"{npx} píxeles en la dirección perpendicular a la traza y "
            f"una resolución de {gsd:g} m por píxel en el nadir. La "
            "órbita es heliosíncrona. a) ¿Qué anchura tiene la franja "
            "(aproximación de Tierra plana)? b) ¿Qué semiángulo de "
            "campo η necesita? c) ¿Cuántos días hacen falta, como "
            "mínimo, para cubrir el ecuador sin huecos?")
    sol = (f"a) {gsd:g} m × {npx} = {con(ancho, 'km', 1)}. "
           f"b) η = arctan(franja/2h) = {es(eta, 2)}° (con la Tierra "
           f"curva, la franja es {con(G.franja(h, eta), 'km', 1)}). "
           f"c) Las trazas sucesivas se separan {con(sep, 'km', 0)} en "
           f"el ecuador: al menos {es(sep / ancho, 1)} días.")
    return enun, sol


EJERCICIOS = [visibilidad, paso_no_cenital, eclipse_beta, franja_camara]
