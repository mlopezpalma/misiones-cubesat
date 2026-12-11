"""Ejercicios paramétricos del capítulo 12 (actitud: representación y
dinámica). Cada función recibe el generador del estudiante y devuelve
(enunciado, solución). Las soluciones se calculan con misiones.actitud."""
import math

import numpy as np

from ejercicios.comun import elegir, redondo
from misiones import actitud as A
from misiones.formato import es
from misiones.orbita import R_T

EJES = {"x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}


def _v(v, dec=3):
    return "(" + "; ".join(es(round(x, dec) + 0.0, dec) for x in v) + ")"


def _sci(x, dec=2):
    e = int(math.floor(math.log10(abs(x))))
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{es(x / 10 ** e, dec)}·10{sup}"


def cuaternion(rng):
    e1, e2 = elegir(rng, [("z", "x"), ("x", "y"), ("y", "z"),
                          ("z", "y")])
    a1 = redondo(rng, 30, 150, 15)
    a2 = redondo(rng, 30, 150, 15)
    q1 = A.q_eje_angulo(EJES[e1], math.radians(a1))
    q2 = A.q_eje_angulo(EJES[e2], math.radians(a2))
    q = A.q_mult(q1, q2)
    v = A.q_a_R(q) @ np.array([1.0, 0, 0])
    enun = (f"Un satélite gira {a1:g}° alrededor de su eje {e1} y "
            f"después {a2:g}° alrededor de su (nuevo) eje {e2}. Con el "
            "convenio del libro (escalar primero, q = q₁ ⊗ q₂): "
            "a) escribe q₁ y q₂; b) calcula q; c) ¿dónde queda, en "
            "ejes inerciales, el eje x del cuerpo?")
    sol = (f"a) q₁ = {_v(q1)}, q₂ = {_v(q2)}. b) q = {_v(q)}. "
           f"c) Primera columna de R(q): {_v(v)}.")
    return enun, sol


def gradiente(rng):
    nombre, dims, m = elegir(rng, [
        ("3U", (0.1, 0.1, 0.3405), 6.0), ("2U", (0.1, 0.1, 0.227), 4.0),
        ("6U", (0.2263, 0.1, 0.366), 12.0)])
    h = redondo(rng, 350, 800, 25)
    frac = redondo(rng, 0.5, 1.0, 0.05)
    I = A.inercia_caja(m * frac, *dims)
    d = np.diag(I)
    t = A.par_gradiente_max(I, h)
    enun = (f"Un {nombre} homogéneo de {es(m * frac, 2)} kg y "
            f"{es(dims[0] * 1e3, 1)} × {es(dims[1] * 1e3, 1)} × "
            f"{es(dims[2] * 1e3, 1)} mm está en una órbita circular de "
            f"{h:g} km. a) Calcula sus momentos principales de inercia. "
            "b) Calcula el par máximo de gradiente de gravedad, "
            "3μ/(2r³)·(I_max − I_min). c) ¿Con qué orientación "
            "respecto a la vertical se alcanza?")
    enun = enun.replace("I_max − I_min", "Imáx − Imín")
    sol = (f"a) {es(d[0], 5)}, {es(d[1], 5)} y {es(d[2], 5)} kg·m². "
           f"b) r = {es(R_T + h, 1)} km; τ = {_sci(t)} N·m. c) Con el "
           "eje de menor inercia a 45° de la vertical, en el plano "
           "que forma con el de mayor inercia.")
    return enun, sol


def magnetico(rng):
    m = redondo(rng, 0.002, 0.05, 0.002)
    h = redondo(rng, 400, 800, 50)
    lat = elegir(rng, ["ecuador magnético", "polo magnético"])
    f = 1.0 if lat.startswith("ecuador") else 2.0
    b = A.campo_dipolo_mod(h, f == 2.0)
    enun = (f"Un CubeSat tiene un dipolo residual de {es(m, 3)} A·m², "
            f"perpendicular al campo. Está a {h:g} km sobre el {lat}. "
            f"Con el dipolo del IGRF-14 (B₀ = {es(A.B0_T * 1e6, 2)} μT "
            "en el ecuador del radio de referencia, a = 6371,2 km) "
            "calcula a) el campo y "
            "b) el par.")
    sol = (f"a) B = {es(f, 0)}·B₀·(a/r)³, con a = 6371,2 km y "
           f"r = 6378,137 km + h: {es(b * 1e6, 2)} μT. "
           f"b) τ = m·B = {_sci(m * b)} N·m.")
    return enun, sol


def intermedio(rng):
    w0 = redondo(rng, 2, 20, 1)
    m = redondo(rng, 8, 14, 0.5)
    I = A.inercia_caja(m, 0.2263, 0.100, 0.366)
    Ix, Iy, Iz = np.diag(I)
    lam = math.radians(w0) * math.sqrt((Iy - Ix) * (Ix - Iz) / (Iy * Iz))
    enun = (f"Un 6U homogéneo de {es(m, 1)} kg (226,3 × 100 × 366 mm) "
            f"gira a {w0:g}°/s alrededor de su eje x, con una "
            "perturbación del 0,1 % en los otros ejes. a) ¿Qué eje "
            "es x: mayor, menor o intermedio? b) Calcula la tasa de "
            "crecimiento λ = ω₀·√((Iy − Ix)(Ix − Iz)/(Iy·Iz)). "
            "c) Estima en cuánto tiempo la perturbación se multiplica "
            "por mil.")
    sol = (f"a) Ix = {es(Ix, 4)}, Iy = {es(Iy, 4)}, Iz = {es(Iz, 4)} "
           "kg·m²: x es el intermedio. "
           f"b) λ = {es(lam, 4)} 1/s. c) ln(1000)/λ = "
           f"{es(math.log(1000) / lam, 0)} s. No depende de la masa: "
           "solo de las proporciones.")
    return enun, sol


EJERCICIOS = [cuaternion, gradiente, magnetico, intermedio]
