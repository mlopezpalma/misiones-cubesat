"""Ejercicios paramétricos del capítulo 9. Cada función recibe el
generador del estudiante y devuelve (enunciado, solución) en Markdown.
Las soluciones se calculan aquí, con la biblioteca del libro."""
import math

from ejercicios.comun import redondo
from misiones import estructura as E
from misiones.formato import con, es

M = E.AL6061
G0 = 9.80665


def placa(rng):
    a = redondo(rng, 0.08, 0.34, 0.01)
    b = redondo(rng, 0.06, 0.10, 0.005)
    h = redondo(rng, 1.0, 3.0, 0.1) / 1e3
    f = E.f_placa_apoyada(a, b, h)
    enun = (f"Una placa de Al 6061-T6 (E = {con(M.E / 1e9, 'GPa', 1)}, "
            f"ρ = {con(M.rho, 'kg/m³', 0)}, ν = {es(M.nu, 2)}) de "
            f"{es(a * 1e3, 0)} × {es(b * 1e3, 0)} × {es(h * 1e3, 1)} mm "
            "está apoyada en sus cuatro bordes. a) Calcula su rigidez a "
            "flexión D. b) Calcula su primera frecuencia propia. c) ¿Qué "
            "frecuencia tendría con el doble de espesor?")
    d = E.rigidez_placa(M.E, h, M.nu)
    sol = (f"a) D = E·h³/(12(1 − ν²)) = {con(d, 'N·m', 3)}. b) "
           f"f = (π/2)·[(1/a)² + (1/b)²]·√(D/(ρh)) = {con(f, 'Hz', 1)}. "
           f"c) f ∝ h (D ∝ h³ y ρh ∝ h): {con(2 * f, 'Hz', 1)}.")
    return enun, sol


def voladizo(rng):
    l = redondo(rng, 0.10, 0.40, 0.01)
    h = redondo(rng, 1.0, 2.5, 0.1) / 1e3
    b = 0.08
    ei = M.E * b * h ** 3 / 12
    m = M.rho * b * h
    f1 = E.f_voladizo(l, ei, m)
    f_fem = E.fem_voladizo(l, ei, m, 1)[0]
    enun = (f"Un panel desplegado de Al 6061-T6 de {es(l * 1e3, 0)} mm "
            f"de largo, 80 mm de ancho y {es(h * 1e3, 1)} mm de espesor "
            "se modela como una viga en voladizo empotrada en la "
            "bisagra. a) Calcula EI y la masa por unidad de longitud. "
            "b) Calcula la primera frecuencia con (βL)² = 3,516. c) "
            "¿Qué da un modelo FEM de un solo elemento?")
    sol = (f"a) EI = {con(ei, 'N·m²', 4)}; m = {con(m, 'kg/m', 4)}. "
           f"b) f₁ = {con(f1, 'Hz', 2)}. c) {con(f_fem, 'Hz', 2)}, un "
           f"{es(100 * (f_fem / f1 - 1), 2)} % por encima: el FEM con "
           "masa consistente sobrestima la frecuencia y converge desde "
           "arriba.")
    return enun, sol


def quemador(rng):
    p = redondo(rng, 0.4, 2.0, 0.1)
    c = redondo(rng, 0.01, 0.05, 0.005)
    g = redondo(rng, 0.002, 0.008, 0.001)
    t0 = redondo(rng, -30, 20, 5)
    dt = 152 - t0
    dtf, tau, t = E.quemador(p, c, g, dt)
    enun = (f"El quemador de un despliegue se modela como un nodo de "
            f"capacidad {con(c, 'J/K', 3)} unido al entorno por "
            f"{con(g, 'W/K', 3)}. Parte de {es(t0, 0)} °C y debe llegar a "
            f"152 °C. a) ¿Qué temperatura final alcanzaría con "
            f"{con(p, 'W', 1)}? b) ¿Cuánto tarda en llegar a 152 °C? c) "
            "¿Cuál es la potencia mínima que corta el hilo?")
    tt = "nunca llega" if math.isinf(t) else con(t, "s", 2)
    sol = (f"a) T₀ + P/G = {con(t0 + dtf, '°C', 0)}. b) τ = C/G = "
           f"{con(tau, 's', 2)}; t = −τ·ln(1 − GΔT/P): {tt}. c) "
           f"G·ΔT = {con(g * dt, 'W', 3)}.")
    return enun, sol


def margen(rng):
    ng = redondo(rng, 8, 25, 1)
    fs = redondo(rng, 1.1, 1.5, 0.05)
    l = redondo(rng, 0.2, 0.34, 0.01)
    h = redondo(rng, 1.0, 2.0, 0.1) / 1e3
    b = 0.08
    q = M.rho * b * h * ng * G0
    mf = q * l * l / 8
    s = E.tension_viga(mf, h, b)
    ms = E.margen_seguridad(M.sy, s, fs)
    enun = (f"Un panel plegado de Al 6061-T6 ({es(l * 1e3, 0)} × 80 × "
            f"{es(h * 1e3, 1)} mm) va sujeto solo en sus extremos (viga "
            f"apoyada) y sufre {ng:g} g cuasiestáticos perpendiculares. "
            "a) Calcula la carga por unidad de longitud y el momento "
            "flector máximo. b) Calcula la tensión máxima. c) Calcula el "
            f"margen de seguridad con FS = {es(fs, 2)} y un límite "
            f"elástico de {con(M.sy / 1e6, 'MPa', 0)}.")
    sol = (f"a) q = ρ·b·h·n·g = {con(q, 'N/m', 2)}; M = qL²/8 = "
           f"{con(mf, 'N·m', 4)}. b) σ = 6M/(b·h²) = "
           f"{con(s / 1e6, 'MPa', 2)}. c) MS = σy/(FS·σ) − 1 = "
           f"{es(ms, 2)}.")
    return enun, sol


EJERCICIOS = [placa, voladizo, quemador, margen]
