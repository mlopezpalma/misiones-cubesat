"""Ejercicios paramétricos del capítulo 5. Cada función recibe el
generador del estudiante y devuelve (enunciado, solución) en Markdown.
Las soluciones se calculan aquí, con la biblioteca del libro."""
import math

from ejercicios.comun import elegir, redondo
from misiones import atmosfera as A
from misiones import cubesat as C
from misiones.formato import con, es
from misiones.orbita import MU, R_T


def _sci(x):
    e = int(math.floor(math.log10(abs(x))))
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{es(x / 10 ** e, 2)}·10{sup}"


def decaimiento(rng):
    nombre = elegir(rng, ["1U", "2U", "3U", "6U"])
    f = C.FORMATOS[nombre]
    m = redondo(rng, 0.5 * f.masa_max_kg, f.masa_max_kg, 0.1)
    h = redondo(rng, 350, 600, 25)
    esc = elegir(rng, ["bajo", "medio", "alto"])
    rho = float(A.densidad(h, esc))
    area = f.superficie_m2 / 4
    b = A.coef_balistico(m, area)
    a = (R_T + h) * 1e3
    v = math.sqrt(MU * 1e9 / a)
    acc = 0.5 * rho * v * v / b
    dv = 2 * math.pi * a * a * rho / b
    enun = (f"Un CubeSat {nombre} de {con(m, 'kg', 1)} gira al azar en "
            f"una órbita circular de {h:g} km. La densidad del aire es "
            f"{_sci(rho)} kg/m³ y CD = 2,2. a) Calcula su área media "
            "(teorema de Cauchy) y su coeficiente balístico B = "
            "m/(CD·A). b) Calcula la deceleración por resistencia. "
            "c) ¿Cuánto baja el semieje mayor en una vuelta?")
    sol = (f"a) S = {con(f.superficie_m2, 'm²', 4)}, ⟨A⟩ = S/4 = "
           f"{con(area, 'm²', 4)}, B = {con(b, 'kg/m²', 1)}. b) v = "
           f"√(μ/a) = {con(v / 1e3, 'km/s', 3)}; a_D = ½ρv²/B = "
           f"{_sci(acc)} m/s². c) Δa = 2πa²ρ/B = {con(dv, 'm', 2)}.")
    return enun, sol


def vida_exponencial(rng):
    h = redondo(rng, 400, 600, 25)
    esc = elegir(rng, ["bajo", "alto"])
    b = redondo(rng, 20, 100, 5)
    hh = A.altura_escala(h, esc)
    rho = float(A.densidad(h, esc))
    a = (R_T + h) * 1e3
    tau = hh * 1e3 * b / (rho * math.sqrt(MU * 1e9 * a)) / A.ANIO_S
    num = A.vida_orbital(h, b, esc)
    enun = (f"Un satélite con B = {b:g} kg/m² está en una órbita "
            f"circular de {h:g} km. Allí la densidad es {_sci(rho)} "
            f"kg/m³ y la altura de escala, {con(hh, 'km', 1)}. a) Estima "
            "su vida orbital con la aproximación exponencial "
            "τ ≈ H·B/(ρ·√(μa)). b) Compárala con la integración "
            "numérica del libro, que da "
            f"{con(num, 'años', 2)}, y explica la diferencia.")
    sol = (f"a) √(μa) = {_sci(math.sqrt(MU * 1e9 * a))} m²/s; τ = "
           f"{_sci(tau * A.ANIO_S)} s = {con(tau, 'años', 2)}. b) "
           f"Diferencia del {es(100 * (tau / num - 1), 0)} %: la "
           "aproximación toma una sola altura de escala y la de las "
           "capas bajas es menor; además, cerca del final la órbita "
           "cae en horas y ese tramo apenas cuenta.")
    return enun, sol


def vela(rng):
    m = redondo(rng, 2.0, 12.0, 0.5)
    b_obj = redondo(rng, 5, 30, 1)
    nombre = "3U" if m <= 6 else "6U"
    a_cuerpo = C.FORMATOS[nombre].superficie_m2 / 4
    area = m / (A.CD * b_obj)
    vela_m2 = max(0.0, 2 * (area - a_cuerpo))
    enun = (f"Un {nombre} de {con(m, 'kg', 1)} que gira al azar debe "
            f"tener B ≤ {b_obj:g} kg/m² para cumplir el plazo de "
            "reentrada. Con CD = 2,2: a) ¿Qué área media necesita? "
            "b) Si añade una vela plana cuadrada que gira con él "
            "(área media = la mitad de su área de una cara), ¿qué "
            "área y qué lado debe tener la vela?")
    sol = (f"a) A = m/(CD·B) = {con(area, 'm²', 4)}; el cuerpo da "
           f"{con(a_cuerpo, 'm²', 4)}. b) Vela = 2·(A − A_cuerpo) = "
           f"{con(vela_m2, 'm²', 3)}, de "
           f"{con(100 * math.sqrt(vela_m2), 'cm', 0)} de lado.")
    return enun, sol


EJERCICIOS = [decaimiento, vida_exponencial, vela]
