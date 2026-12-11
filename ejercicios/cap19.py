"""Ejercicios paramétricos del capítulo 19 (propulsión). Cada función
recibe el generador del estudiante y devuelve (enunciado, solución)."""
from ejercicios.comun import elegir, redondo
from misiones import propulsion as P
from misiones.formato import con, es, pc


def cohete(rng):
    m0 = redondo(rng, 2.0, 12.0, 0.5)
    dv = redondo(rng, 10, 400, 10)
    isp = elegir(rng, [65.0, 220.0, 1200.0, 2500.0])
    m = P.masa_propulsante(dv, isp, m0)
    enun = (f"Un CubeSat de {es(m0, 1)} kg necesita {dv:g} m/s con un "
            f"propulsor de {isp:g} s de impulso específico. a) Calcula "
            "la velocidad de salida. b) Calcula la masa de propulsante. "
            "c) ¿Qué fracción de la masa inicial es?")
    sol = (f"a) g₀·Isp = {con(P.G0 * isp, 'm/s', 0)}. b) "
           f"m₀·(1 − exp(−Δv/vₑ)) = {con(m * 1e3, 'g', 1)}. c) "
           f"{pc(m / m0, 2)}.")
    return enun, sol


def gas_frio(rng):
    gas = elegir(rng, [("N₂", 1.4, 0.0280134), ("Ar", 5 / 3, 0.039948),
                       ("He", 5 / 3, 0.0040026)])
    t = redondo(rng, 250, 350, 10)
    r = elegir(rng, [0.01, 0.005, 0.02])
    isp_inf = P.isp_ideal(gas[1], gas[2], t)
    isp = P.isp_ideal(gas[1], gas[2], t, r)
    enun = (f"Un propulsor de gas frío usa {gas[0]} (γ = "
            f"{es(gas[1], 3)}, M = {es(gas[2] * 1e3, 3)} g/mol) a "
            f"{t:g} K. a) Calcula el impulso específico ideal con "
            "expansión infinita. b) Calcula el impulso específico con "
            f"una presión de salida igual a {es(r, 3)} veces la de la "
            "cámara. c) ¿Por qué un gas más ligero da más Isp?")
    sol = (f"a) {con(isp_inf, 's', 1)}. b) {con(isp, 's', 1)}. c) "
           "Porque vₑ va como √(T₀/M): con la misma temperatura, las "
           "moléculas ligeras van más deprisa.")
    return enun, sol


def electrica(rng):
    p = redondo(rng, 5, 40, 5)
    isp = elegir(rng, [800.0, 1500.0, 2500.0])
    eta = elegir(rng, [0.3, 0.4, 0.5])
    m0 = redondo(rng, 3, 12, 1)
    dv = redondo(rng, 20, 200, 10)
    f = P.empuje_electrico(p, isp, eta)
    t = P.tiempo_maniobra(dv, m0, f)
    enun = (f"Un propulsor eléctrico recibe {p:g} W con una eficiencia "
            f"de {pc(eta, 0)} y un impulso específico de {isp:g} s. "
            f"a) Calcula su empuje. b) ¿Cuánto tiempo necesita para dar "
            f"{dv:g} m/s a un satélite de {m0:g} kg? c) ¿Qué pasaría "
            "con el empuje si doblaras el impulso específico?")
    sol = (f"a) 2ηP/(g₀·Isp) = {con(f * 1e3, 'mN', 3)}. b) m·Δv/F = "
           f"{con(t / 3600, 'h', 1)}. c) Se reduciría a la mitad: a "
           "potencia fija, empuje y velocidad de salida se reparten "
           "la misma potencia del chorro, F·vₑ/2.")
    return enun, sol


def evasion(rng):
    h = redondo(rng, 400, 700, 25)
    dv = elegir(rng, [0.02, 0.05, 0.1, 0.2])
    import math
    n = math.sqrt(P.MU / (P.R_T + h) ** 3)
    t = 2 * math.pi / n
    x, y = P.separacion_cw(dv, h, t / 2)
    _, y1 = P.separacion_cw(dv, h, t)
    enun = (f"Un satélite en órbita circular a {h:g} km da un impulso "
            f"tangencial de {es(dv, 2)} m/s hacia delante para evitar "
            "una colisión. a) Calcula su periodo. b) ¿Cuánto sube media "
            "órbita después? c) ¿Cuánto se ha retrasado a lo largo de "
            "la traza al cabo de una órbita?")
    sol = (f"a) {con(t / 60, 'min', 2)}. b) 4Δv/n = {con(x, 'm', 0)}. "
           f"c) 3Δv·T = {con(abs(y1), 'm', 0)}.")
    return enun, sol


EJERCICIOS = [cohete, gas_frio, electrica, evasion]
