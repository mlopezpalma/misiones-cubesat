"""Ejercicios paramétricos del capítulo 22 (gestión del proyecto).
Cada función recibe el generador del estudiante y devuelve
(enunciado, solución)."""
from ejercicios.comun import elegir, redondo
from misiones import proyecto as PR
from misiones.formato import con, es, pc


def pert(rng):
    a = redondo(rng, 2, 8, 1)
    m = a + redondo(rng, 1, 6, 1)
    b = m + redondo(rng, 2, 20, 1)
    media = PR.media_pert((a, m, b))
    tri = (a + m + b) / 3
    enun = (f"Una tarea se estima en {a:g} semanas en el mejor caso, "
            f"{m:g} en el más probable y {b:g} en el peor. a) Calcula "
            "la media de PERT, (a + 4m + b)/6, y la de una triangular, "
            "(a + m + b)/3. b) ¿Por qué las dos superan a la probable? "
            "c) ¿Qué pasa con la duración del proyecto si diez tareas "
            "así van en paralelo?")
    sol = (f"a) PERT {con(media, 'semanas', 2)}; triangular "
           f"{con(tri, 'semanas', 2)}. b) La distribución es asimétrica "
           "hacia la derecha: hay más margen para retrasarse que para "
           "adelantarse. c) El proyecto espera a la más lenta: su "
           "duración esperada supera a la media de cada una (sesgo de "
           "fusión).")
    return enun, sol


def valor_ganado(rng):
    bac = redondo(rng, 80000, 300000, 10000)
    pv = redondo(rng, 0.3, 0.7, 0.05) * bac
    ev = pv * redondo(rng, 0.7, 1.2, 0.05)
    ac = ev * redondo(rng, 0.8, 1.4, 0.05)
    v = PR.valor_ganado(pv, ev, ac, bac)
    enun = (f"Un proyecto de {con(bac, '€', 0)} lleva planificado "
            f"{con(pv, '€', 0)} de trabajo, ha hecho trabajo por valor de "
            f"{con(ev, '€', 0)} y ha gastado {con(ac, '€', 0)}. a) Calcula "
            "SPI y CPI. b) ¿Va adelantado o retrasado? ¿Por encima o por "
            "debajo del presupuesto? c) Estima el coste final si sigue "
            "igual.")
    sol = (f"a) SPI = EV/PV = {es(v['spi'], 2)}; CPI = EV/AC = "
           f"{es(v['cpi'], 2)}. b) "
           f"{'adelantado' if v['spi'] >= 1 else 'retrasado'}; "
           f"{'por debajo' if v['cpi'] >= 1 else 'por encima'} del "
           f"presupuesto. c) EAC = BAC/CPI = {con(v['eac'], '€', 0)}.")
    return enun, sol


def fmeca(rng):
    g = elegir(rng, list(PR.GRAVEDAD))
    p = elegir(rng, [0.5, 0.2, 0.05, 0.01, 1e-3, 1e-4, 1e-6])
    cn, crit = PR.criticidad(g, p)
    enun = (f"Un modo de fallo tiene gravedad {g} y una probabilidad "
            f"de {es(p, 6).rstrip('0').rstrip(',')} en la misión. Con "
            "las escalas de ejemplo de la ECSS-Q-ST-30-02C: a) da su SN "
            "y su PN; b) calcula su CN; c) ¿hace crítico al elemento?")
    sol = (f"a) SN = {PR.GRAVEDAD[g]}, PN = "
           f"{PR.numero_probabilidad(p)}. b) CN = {cn}. c) "
           f"{'Sí' if crit else 'No'}: es crítico si la gravedad es "
           "catastrófica o si CN ≥ 6.")
    return enun, sol


def equipo(rng):
    q = redondo(rng, 0.1, 0.4, 0.05)
    n = int(rng.integers(2, 9))
    f = PR.permanencia(q, n)
    enun = (f"En un equipo universitario, cada persona deja el proyecto "
            f"con probabilidad {pc(q, 0)} cada semestre. a) ¿Qué "
            f"fracción del equipo inicial sigue al cabo de {n} "
            "semestres? b) ¿Cuántos semestres pasan hasta que queda "
            "menos de la mitad? c) ¿Qué consecuencia tiene para la "
            "documentación?")
    k = 1
    while PR.permanencia(q, k) >= 0.5:
        k += 1
    sol = (f"a) (1 − q)ⁿ = {pc(f, 1)}. b) {k}. c) Lo que no está "
           "escrito se va con quien se va: diseño, decisiones y "
           "procedimientos deben poder leerse sin su autor.")
    return enun, sol


EJERCICIOS = [pert, valor_ganado, fmeca, equipo]
