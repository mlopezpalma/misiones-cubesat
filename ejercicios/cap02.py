"""Ejercicios paramétricos del capítulo 2 (ingeniería de sistemas).
Cada función recibe el generador del estudiante y devuelve
(enunciado, solución) en Markdown."""
import math

from ejercicios.comun import elegir, redondo
from misiones import cubesat as C
from misiones.formato import con, es, pc


def margen_masa(rng):
    fm = elegir(rng, ["1U", "2U", "3U", "6U"])
    adm = C.FORMATOS[fm].masa_max_kg
    basica = redondo(rng, 0.6 * adm, 0.85 * adm, 0.01)
    mga = round(basica * redondo(rng, 0.05, 0.20, 0.01), 3)
    prev = basica + mga
    m = (adm - prev) / basica
    enun = (f"Un {fm} (masa admisible {con(adm, 'kg', 2)}) tiene una "
            f"masa básica de {con(basica, 'kg', 2)} y una MGA de "
            f"{con(mga, 'kg', 3)}. a) Calcula la masa prevista. b) "
            "Calcula el margen de masa con la definición de "
            "GSFC-STD-1000 Rev. I. c) ¿Pasaría la PDR (> 10 %) y la "
            "CDR (> 5 %)?")
    sol = (f"a) {con(prev, 'kg', 3)}. b) (admisible − prevista)/básica"
           f" = {pc(m, 1)}. c) PDR: {'sí' if m > 0.10 else 'no'}; "
           f"CDR: {'sí' if m > 0.05 else 'no'}.")
    return enun, sol


def datos(rng):
    tasa = elegir(rng, [9600, 19200, 38400, 250000, 1000000])
    pasos = int(rng.integers(2, 9))
    minutos = redondo(rng, 4, 10, 0.5)
    ef = redondo(rng, 0.5, 0.9, 0.05)
    cap = tasa * pasos * minutos * 60 * ef / 8e6
    gen = round(cap * redondo(rng, 0.5, 1.3, 0.05), 2)
    m = (cap - gen) / cap
    enun = (f"Un CubeSat genera {con(gen, 'MB', 2)} al día. Su enlace de "
            f"bajada transmite a {es(tasa, 0)} bit/s, con {pasos} pasos "
            f"útiles al día de {es(minutos, 1)} min y una eficiencia de "
            f"protocolo de {es(ef, 2)}. a) ¿Cuántos MB puede bajar al "
            "día? b) ¿Qué margen tiene el presupuesto de datos? "
            "c) ¿Cuántos pasos harían falta como mínimo?")
    sol = (f"a) {con(cap, 'MB', 2)}. b) (capacidad − generado)/"
           f"capacidad = {pc(m, 1)}"
           + (" (negativo: no cierra)" if m < 0 else "") + ". c) "
           f"{math.ceil(gen / (cap / pasos))} pasos.")
    return enun, sol


def incertidumbre(rng):
    n = int(rng.integers(4, 16))
    s = redondo(rng, 10, 80, 5)
    enun = (f"Un presupuesto tiene {n} elementos, cada uno con una "
            f"incertidumbre de masa σ = {es(s, 0)} g. a) ¿Cuál es la "
            "incertidumbre del total si los errores son "
            "independientes? b) ¿Y si están totalmente correlados? "
            "c) ¿Cuál de las dos hipótesis es la prudente y por qué?")
    sol = (f"a) √n·σ = {con(math.sqrt(n) * s, 'g', 1)}. b) n·σ = "
           f"{con(n * s, 'g', 0)}. c) La correlada: un error común "
           "(un material más denso, un cableado mal estimado) afecta "
           "a todos a la vez.")
    return enun, sol


def ciclo(rng):
    disp = redondo(rng, 2.0, 8.0, 0.1)
    base = round(disp * redondo(rng, 0.5, 0.75, 0.01), 2)
    ptx = redondo(rng, 2.0, 10.0, 0.5)
    obj = elegir(rng, [0.10, 0.15, 0.20])
    c = (disp * (1 - obj) - base) / ptx
    enun = (f"Un satélite dispone de {con(disp, 'W', 1)} de media a fin "
            f"de vida y consume {con(base, 'W', 2)} sin transmitir. Su "
            f"transmisor consume {con(ptx, 'W', 1)}. ¿Qué fracción del "
            f"tiempo, y cuántos minutos al día, puede transmitir sin "
            f"bajar de un margen de potencia del {pc(obj, 0)}?")
    sol = (f"(disp·(1 − margen) − base)/Ptx = {pc(c, 2)}, unos "
           f"{con(c * 1440, 'min', 0)} al día.")
    return enun, sol


EJERCICIOS = [margen_masa, datos, incertidumbre, ciclo]
