"""Ejercicios paramétricos del capítulo 3 (normativa). Cada función
recibe el generador del estudiante y devuelve (enunciado, solución)
en Markdown."""
import math

from ejercicios.comun import elegir, redondo
from misiones import orbita as O
from misiones.formato import con, es


def huella(rng):
    h = redondo(rng, 300, 900, 25)
    el = elegir(rng, [0, 5, 10, 15, 20])
    lam = O.angulo_central_max(h, el)
    enun = (f"Un CubeSat vuela a {h:g} km. Una estación lo recibe si lo "
            f"ve con una elevación de {el}° o más. a) Calcula el "
            "semiángulo central λ del círculo de visibilidad. b) "
            "Calcula su diámetro sobre la superficie. c) ¿Qué fracción "
            "de la superficie terrestre cubre?")
    sol = (f"a) λ = 90° − el − arcsen(R·cos el/(R + h)) = "
           f"{con(math.degrees(lam), '°', 2)}. b) 2λR = "
           f"{con(2 * lam * O.R_T, 'km', 0)}. c) (1 − cos λ)/2 = "
           f"{es(100 * O.fraccion_area_visible(h, el), 2)} %.")
    return enun, sol


def dfp(rng):
    p = redondo(rng, 0.5, 5.0, 0.5)
    g = elegir(rng, [0.0, 2.0, 5.0])
    h = redondo(rng, 350, 800, 25)
    el = elegir(rng, [5, 10, 30, 60, 90])
    d = O.distancia_oblicua(h, el)
    s = p * 10 ** (g / 10) / (4 * math.pi * (d * 1e3) ** 2)
    enun = (f"Un CubeSat a {h:g} km emite {es(p, 1)} W con una antena "
            f"de {es(g, 1)} dBi hacia una estación que lo ve a {el}° de "
            "elevación. a) Calcula la distancia. b) Calcula la "
            "densidad de flujo de potencia en la estación, en W/m² y "
            "en dB(W/m²).")
    sol = (f"a) {con(d, 'km', 0)}. b) P·G/(4π·d²) = "
           f"{es(s * 1e12, 3)}·10⁻¹² W/m², "
           f"{es(10 * math.log10(s), 1)} dB(W/m²).")
    return enun, sol


def resolucion32(rng):
    n = int(rng.integers(1, 15))
    anios = redondo(rng, 0.5, 5, 0.5)
    m = elegir(rng, [1.3, 4.0, 12.0, 24.0, 150.0])
    fallos = []
    if anios > 3:
        fallos.append("más de 3 años")
    if n > 10:
        fallos.append("más de 10 satélites")
    if m > 100:
        fallos.append("masa típica de más de 100 kg (nota 1)")
    enun = (f"Una misión tiene {n} satélites de {es(m, 1)} kg y "
            f"durará {es(anios, 1)} años. ¿Se puede acoger a la "
            "Resolución 32 (CMR-19)? Si no, ¿por qué?")
    sol = ("Sí, si además usa bandas no sujetas a la coordinación de "
           "la sección II del artículo 9 y puede dejar de emitir de "
           "inmediato." if not fallos else
           "No: " + "; ".join(fallos) + ".")
    return enun, sol


def reentrada(rng):
    op = redondo(rng, 0.5, 4, 0.5)
    vida = redondo(rng, 1, 40, 0.5)
    tras = max(0.0, vida - op)
    enun = (f"Un CubeSat tiene una vida orbital estimada de {es(vida, 1)} "
            f"años desde el lanzamiento y una misión de {es(op, 1)} "
            "años. ¿Cumple el plazo de 25 años de la IADC? ¿Y el de 5 "
            "años de la FCC y de la ESA?")
    sol = (f"Tras el fin de misión permanece {es(tras, 1)} años: "
           f"IADC {'sí' if tras <= 25 else 'no'}; "
           f"FCC y ESA {'sí' if tras <= 5 else 'no'}.")
    return enun, sol


EJERCICIOS = [huella, dfp, resolucion32, reentrada]
