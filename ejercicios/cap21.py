"""Ejercicios paramétricos del capítulo 21 (operaciones). Cada función
recibe el generador del estudiante y devuelve (enunciado, solución)."""
import numpy as np

from ejercicios.comun import elegir, redondo
from misiones import operaciones as P
from misiones.formato import con, es

SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def cient(x):
    """Cifras pequeñas como 1,4·10⁻⁷."""
    if x == 0 or x >= 0.01:
        return es(x, 3)
    e = int(np.floor(np.log10(x)))
    return f"{es(x / 10 ** e, 2)}·10" + str(e).translate(SUP)


def paso(rng):
    dur = redondo(rng, 240, 720, 30)
    tasa = elegir(rng, [1200, 4800, 9600, 19200, 38400])
    ef = redondo(rng, 0.5, 0.9, 0.05)
    b = P.bytes_por_paso(dur, tasa, ef, 30.0)
    enun = (f"Un paso dura {dur:g} s. La radio transmite a {tasa} bit/s "
            f"y la eficiencia del protocolo es {es(ef, 2)}; la "
            "adquisición de la señal gasta los primeros 30 s. a) ¿Cuántos "
            "kilobytes útiles baja el paso? b) ¿Cuántas imágenes de "
            "200 kB? c) ¿Qué parte del paso se pierde en la adquisición?")
    sol = (f"a) ({dur:g} − 30) s · {tasa} bit/s · {es(ef, 2)} / 8 = "
           f"{con(b / 1e3, 'kB', 1)}. b) {int(b // 200e3)}. "
           f"c) {es(100 * 30 / dur, 1)} %.")
    return enun, sol


def falsas(rng):
    k = redondo(rng, 2.0, 4.0, 0.25)
    n = elegir(rng, [1, 2, 3])
    m = elegir(rng, [720, 1440, 2880, 8640])
    fa = P.falsas_alarmas_dia(k, m, n)
    enun = (f"Un canal de telemetría con ruido gaussiano se muestrea "
            f"{m} veces al día y tiene un límite a {es(k, 2)}σ de su "
            f"media. La alarma salta con {n} muestras seguidas fuera. "
            "a) ¿Qué probabilidad tiene una muestra de superar el "
            "límite? b) ¿Cuántas falsas alarmas al día esperas? "
            "c) ¿Qué precio tiene subir la persistencia?")
    sol = (f"a) Q(k) = {cient(P.q_normal(k))}. b) n·(1 − p)·pᴺ = "
           f"{cient(fa)} al día. c) La alarma de "
           f"una anomalía real llega {n - 1} muestras más tarde, y una "
           "anomalía que dura menos que N muestras no se ve.")
    return enun, sol


def tendencia(rng):
    b = redondo(rng, -40, -5, 1) / 1e3
    v0 = redondo(rng, 8.0, 8.2, 0.01)
    y = v0 + b * np.arange(6) + rng.normal(0, 0.004, 6).round(3)
    y = np.round(y, 3)
    a, bb, eb = P.tendencia(np.arange(6), y)
    tc = P.cruce(a, bb, 7.8)
    enun = ("La tensión mínima diaria de la batería en los últimos seis "
            "días fue " + ", ".join(es(v, 3) for v in y) + " V. "
            "a) Ajusta una recta y da su pendiente con su error típico. "
            "b) ¿Es la bajada significativa a 3σ? c) ¿Qué día cruzaría "
            "el límite de 7,8 V si siguiera igual?")
    sig = "sí" if bb + 3 * eb < 0 else "no"
    sol = (f"a) b = {con(1e3 * bb, 'mV/día', 1)} ± "
           f"{con(1e3 * eb, 'mV/día', 1)}. b) {sig}. c) Día "
           f"{es(tc, 1)} (contando desde el primero como 0), si la "
           "degradación fuera lineal; si se acelera, antes.")
    return enun, sol


def cola(rng):
    gen = redondo(rng, 300, 3000, 50)
    cap = redondo(rng, 400, 1500, 50)
    dias = int(rng.integers(5, 15))
    q = P.cola([gen * 1e3] * dias, [cap * 1e3] * dias)[-1]
    enun = (f"El satélite genera {gen:g} kB al día y puede bajar "
            f"{cap:g} kB al día. a) ¿Cuántos datos esperan a bordo al "
            f"cabo de {dias} días? b) ¿Cuántas estaciones iguales harían "
            "falta para que la cola no crezca? c) Propón otra solución.")
    n_est = int(np.ceil(gen / cap))
    sol = (f"a) {con(q / 1e6, 'MB', 2)}. b) {n_est} (si los pasos no se "
           "solapan). c) Generar menos (comprimir, elegir qué imágenes "
           "bajar), subir la tasa (otra banda) o usar una red de "
           "estaciones.")
    return enun, sol


EJERCICIOS = [paso, falsas, tendencia, cola]
