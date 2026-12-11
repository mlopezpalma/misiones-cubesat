"""Ejercicios paramétricos del capítulo 13 (actitud: determinación y
control). Cada función recibe el generador del estudiante y devuelve
(enunciado, solución). Las soluciones se calculan con misiones.actitud."""
import math

import numpy as np

from ejercicios.comun import elegir, redondo
from misiones import actitud as A
from misiones.formato import es

RHO_CU = 1 / 58 * 1e-6          # Ω·m, patrón IACS


def _v(v, dec=3):
    return "(" + "; ".join(es(round(x, dec) + 0.0, dec) for x in v) + ")"


def _sci(x, dec=2):
    e = int(math.floor(math.log10(abs(x))))
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{es(x / 10 ** e, dec)}·10{sup}"


def ruido_magnetometro(rng):
    ruido = redondo(rng, 100, 800, 20)          # nT
    h = redondo(rng, 400, 800, 50)
    polo = elegir(rng, [False, True])
    b = A.campo_dipolo_mod(h, polo)
    sitio = "un polo magnético" if polo else "el ecuador magnético"
    ang = math.degrees(ruido * 1e-9 / b)
    enun = (f"Un magnetómetro tiene un ruido de {ruido:g} nT por eje. El "
            f"satélite está a {h:g} km sobre {sitio}. a) ¿Qué campo mide "
            "(dipolo del IGRF-14)? b) ¿Qué error angular, del orden de "
            "ruido/B, tiene la dirección medida? c) ¿Dónde mide mejor la "
            "dirección, en el ecuador o en el polo?")
    sol = (f"a) {es(b * 1e6, 2)} μT. b) {es(ang, 2)}°. c) En el polo, "
           "donde el campo es el doble y el error angular, la mitad.")
    return enun, sol


def triad(rng):
    eje = elegir(rng, ["x", "y", "z"])
    ang = redondo(rng, 30, 150, 10)
    e = {"x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}[eje]
    q = A.q_eje_angulo(e, math.radians(ang))
    At = A.actitud(q)
    r1, r2 = np.array([1.0, 0, 0]), np.array([0.0, 1, 1]) / math.sqrt(2)
    b1, b2 = At @ r1, At @ r2
    Ae = A.triad(b1, b2, r1, r2)
    enun = (f"El sensor de Sol mide s = {_v(b1)} y el magnetómetro, "
            f"b = {_v(b2)}, en ejes del cuerpo. En ejes inerciales, "
            f"s = (1; 0; 0) y b = (0; 0,707; 0,707). a) Construye las "
            "dos tríadas. b) Calcula la matriz de actitud con TRIAD. "
            "c) Obtén el cuaternión y el giro equivalente.")
    sol = ("a) t₁ = s, t₂ = s × b/|s × b| y t₃ = t₁ × t₂, en ejes del "
           "cuerpo y en inerciales; A = [t(cuerpo)]·[t(inercial)]ᵀ. "
           f"b) Filas de A: {'; '.join(_v(f) for f in Ae)}. c) q = "
           f"{_v(A.q_de_actitud(Ae))}: un giro de {ang:g}° alrededor "
           f"del eje {eje}.")
    return enun, sol


def magnetopar(rng):
    n = int(redondo(rng, 100, 400, 20))
    lado = redondo(rng, 0.05, 0.09, 0.005)
    d = elegir(rng, [0.15e-3, 0.20e-3, 0.25e-3])
    v = elegir(rng, [3.3, 5.0])
    largo = n * 4 * lado
    R = RHO_CU * largo / (math.pi * d * d / 4)
    i = v / R
    m = n * i * lado ** 2
    tau = m * A.campo_dipolo_mod(500.0)
    enun = (f"Una bobina cuadrada de núcleo de aire tiene {n} espiras de "
            f"{es(lado * 1e3, 0)} mm de lado, de hilo de cobre de "
            f"{es(d * 1e3, 2)} mm, alimentada a {es(v, 1)} V "
            "(ρ = 1/58 Ω·mm²/m). a) Calcula la longitud del hilo y su "
            "resistencia. b) La corriente, la potencia y el dipolo. "
            "c) El par máximo a 500 km sobre el ecuador magnético.")
    sol = (f"a) {es(largo, 1)} m; {es(R, 1)} Ω. b) {es(i * 1e3, 0)} mA; "
           f"{es(v * i, 2)} W; m = N·I·A = {es(m, 3)} A·m². c) "
           f"{_sci(tau)} N·m.")
    return enun, sol


def ganancias_pd(rng):
    ts = redondo(rng, 30, 180, 10)
    zeta = elegir(rng, [0.6, 0.7, 0.8, 0.9])
    ix = redondo(rng, 0.03, 0.20, 0.01)
    wn = 4 / (zeta * ts)
    enun = (f"Un satélite con I = {es(ix, 2)} kg·m² alrededor del eje de "
            f"giro se controla con τ = −Kp·θ − Kd·ω. Se pide un tiempo "
            f"de establecimiento de {ts:g} s (criterio del 2 %, "
            f"ts ≈ 4/(ζ·ωn)) y ζ = {es(zeta, 1)}. a) Calcula ωn. "
            "b) Calcula Kp y Kd. c) ¿Qué par pide para un error de 5°?")
    sol = (f"a) ωn = {es(wn, 4)} rad/s. b) Kp = I·ωn² = "
           f"{_sci(ix * wn * wn)} N·m/rad; Kd = 2ζωn·I = "
           f"{_sci(2 * zeta * wn * ix)} N·m·s/rad. c) "
           f"{_sci(ix * wn * wn * math.radians(5))} N·m.")
    return enun, sol


EJERCICIOS = [ruido_magnetometro, triad, magnetopar, ganancias_pd]
