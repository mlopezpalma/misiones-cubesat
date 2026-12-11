"""Ejercicios paramétricos del capítulo 20 (AIT). Cada función recibe
el generador del estudiante y devuelve (enunciado, solución)."""
import math

from ejercicios.comun import elegir, redondo
from misiones import ait as A
from misiones.formato import con, es


def meseta(rng):
    a = redondo(rng, 0.02, 0.20, 0.01)
    f1 = elegir(rng, [20.0, 50.0, 80.0, 100.0])
    f2 = elegir(rng, [500.0, 800.0, 1000.0, 2000.0])
    g = A.grms([(f1, a), (f2, a)])
    g3 = A.grms([(f1, a * 10 ** 0.3), (f2, a * 10 ** 0.3)])
    enun = (f"Un perfil de vibración aleatoria es plano, de "
            f"{es(a, 2)} g²/Hz, entre {f1:g} y {f2:g} Hz, y nulo fuera. "
            "a) Calcula su valor eficaz en grms. b) ¿Cuánto vale si "
            "se sube 3 dB? c) ¿Por qué 3 dB no doblan los grms?")
    sol = (f"a) √({es(a, 2)} · {es(f2 - f1, 0)}) = {con(g, 'grms', 2)}. "
           f"b) {con(g3, 'grms', 2)}: el ASD se multiplica por "
           f"10⁰˒³ ≈ 2 y los grms por √2. c) +3 dB es el doble de "
           "potencia (de ASD), no de amplitud.")
    return enun, sol


def miles(rng):
    fn = redondo(rng, 100, 600, 20)
    q = elegir(rng, [10.0, 15.0, 20.0, 25.0, 30.0])
    a = float(A.asd(A.GEVS_CALIF, fn))
    g = A.miles(fn, q, a)
    d = A.desplazamiento_rms(g, fn)
    enun = (f"Una tarjeta de un CubeSat tiene su primer modo a {fn:g} Hz "
            f"con Q = {q:g}. Se ensaya con el perfil de calificación de "
            "GEVS (0,16 g²/Hz de 50 a 800 Hz). a) Estima su respuesta "
            "eficaz con la ecuación de Miles. b) Estima su "
            "desplazamiento eficaz y el de 3σ. c) ¿Qué hipótesis de la "
            "ecuación de Miles hay que comprobar?")
    sol = (f"a) √(π/2 · {fn:g} · {q:g} · {es(a, 3)}) = "
           f"{con(g, 'grms', 1)}. b) x = a/(2πfn)² = "
           f"{con(d * 1e3, 'mm', 3)}; 3σ: {con(3 * d * 1e3, 'mm', 2)}. "
           "c) Un solo grado de libertad y un ASD casi plano en un "
           "ancho de banda del orden de fn/Q alrededor de fn.")
    return enun, sol


def sin_fallos(rng):
    r = elegir(rng, [0.80, 0.90, 0.95, 0.97, 0.99])
    c = elegir(rng, [0.50, 0.80, 0.90, 0.95])
    n = A.pruebas_necesarias(r, c)
    k = int(rng.integers(3, 16))
    rk = A.fiabilidad_demostrada(k, c)
    enun = (f"Quieres demostrar que el despliegue de la antena funciona "
            f"con una fiabilidad de al menos {es(r, 2)} y una confianza "
            f"del {100 * c:g} %. a) ¿Cuántos despliegues seguidos sin "
            f"fallo necesitas? b) Si solo puedes hacer {k}, ¿qué "
            "fiabilidad demuestras con esa confianza? c) ¿Qué "
            "supone el cálculo sobre las pruebas?")
    sol = (f"a) n = ln(1 − C)/ln R = {n}. b) R = (1 − C)^(1/n) = "
           f"{es(rk, 3)}. c) Que son independientes, iguales al uso real "
           "y con el mismo hardware que vuela (o uno idéntico).")
    return enun, sol


def tau(rng):
    m = redondo(rng, 1.0, 8.0, 0.5)
    eps = redondo(rng, 0.3, 0.9, 0.05)
    t = elegir(rng, [253.15, 273.15, 293.15, 313.15])
    area = elegir(rng, [0.06, 0.156, 0.245])
    tau_s = A.tau_radiativa(m, 900.0, eps, area, t)
    enun = (f"Un CubeSat de {es(m, 1)} kg, calor específico medio "
            f"900 J/(kg·K), superficie {es(area, 3)} m² y emisividad "
            f"{es(eps, 2)} está en una cámara de vacío térmico cuya "
            f"camisa está cerca de {es(t - 273.15, 0)} °C. a) Calcula "
            "su constante de tiempo radiativa. b) ¿Cuánto tarda en "
            "pasar de estar a 40 °C de la camisa a estar a 2 °C? "
            "c) ¿Por qué tarda más cuanto más frío está?")
    sol = (f"a) τ = m·c/(4εσAT³) = {con(tau_s / 3600, 'h', 2)}. "
           f"b) τ·ln(40/2) = {con(tau_s * math.log(20) / 3600, 'h', 1)}"
           ". c) La potencia radiada va como T⁴: su derivada, 4εσAT³, "
           "baja con T y el intercambio se hace más lento.")
    return enun, sol


EJERCICIOS = [meseta, miles, sin_fallos, tau]
