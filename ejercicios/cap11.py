"""Ejercicios paramétricos del capítulo 11. Cada función recibe el
generador del estudiante y devuelve (enunciado, solución) en Markdown.
Las soluciones se calculan aquí, con la biblioteca del libro."""
from ejercicios.comun import elegir, redondo
from misiones import termico as T
from misiones.formato import con, es

S0 = 1360.8


def placa(rng):
    nom = elegir(rng, list(T.ACABADOS))
    a, e = T.ACABADOS[nom]
    q = redondo(rng, 0.5, 3.0, 0.5)
    area = 0.01
    t0 = (a * S0 / (e * T.SIGMA)) ** 0.25
    t1 = ((a * S0 * area + q) / (e * T.SIGMA * area)) ** 0.25
    acab = nom[0].lower() + nom[1:]
    enun = (f"Una placa de 10 × 10 cm con {acab} (α = {es(a, 2)}, "
            f"ε = {es(e, 2)}) mira al Sol ({es(S0, 1)} W/m²) lejos de la "
            "Tierra, con la cara de atrás aislada. a) ¿Qué temperatura "
            f"de equilibrio alcanza? b) ¿Y si disipa {con(q, 'W', 1)}? "
            "c) ¿Qué propiedad del acabado decide la temperatura sin "
            "disipación?")
    sol = (f"a) T = ⁴√(α·S/(ε·σ)) = {con(t0 - T.K0, '°C', 1)}. b) "
           f"T = ⁴√((α·S·A + Q)/(ε·σ·A)) = {con(t1 - T.K0, '°C', 1)}. "
           "c) El cociente α/ε; con disipación, también ε por sí sola.")
    return enun, sol


def vista(rng):
    h = redondo(rng, 300, 1500, 50)
    psi = elegir(rng, [0, 30, 60, 90, 120])
    f = T.f_placa_tierra(h, psi)
    fn = T.f_placa_tierra(h, 0)
    enun = (f"Un satélite vuela a {h:g} km. a) ¿Con qué semiángulo ve la "
            "Tierra? b) ¿Cuál es el factor de vista de una placa que "
            "mira al nadir? c) ¿Y el de una placa cuya normal forma "
            f"{psi}° con el nadir? (Usa `termico.f_placa_tierra`.)")
    sol = (f"a) ρ = arcsen(R/(R + h)) = "
           f"{con(T.rho_tierra(h) * 57.29577951308232, '°', 1)}. b) "
           f"(R/(R + h))² = {es(fn, 3)}. c) {es(f, 3)}.")
    return enun, sol


def tau(rng):
    m = redondo(rng, 1.0, 6.0, 0.5)
    c = redondo(rng, 800, 1000, 50)
    area = redondo(rng, 0.06, 0.20, 0.01)
    eps = redondo(rng, 0.6, 0.9, 0.05)
    t = redondo(rng, 250, 310, 10)
    tau_s = m * c / (4 * eps * T.SIGMA * area * t ** 3)
    enun = (f"Un CubeSat de {con(m, 'kg', 1)}, calor específico medio "
            f"{con(c, 'J/(kg·K)', 0)}, superficie {con(area, 'm²', 2)} y "
            f"emisividad {es(eps, 2)} está a {t:g} K. a) Linealiza la "
            "radiación y calcula su conductancia radiativa al espacio. "
            "b) Calcula su constante de tiempo. c) Compárala con un "
            "eclipse de 35 min: ¿se enfría del todo?")
    g = 4 * eps * T.SIGMA * area * t ** 3
    sol = (f"a) G = 4·ε·σ·A·T³ = {con(g, 'W/K', 3)}. b) τ = m·c/G = "
           f"{con(tau_s / 60, 'min', 0)}. c) Con τ = "
           f"{con(tau_s / 60, 'min', 0)}, en 35 min recorre un "
           f"{es(100 * (1 - 2.718281828 ** (-35 * 60 / tau_s)), 0)} % "
           "del camino hacia su temperatura de sombra: no del todo.")
    return enun, sol


def calentador(rng):
    g = redondo(rng, 0.01, 0.08, 0.005)
    t_bat = redondo(rng, 0, 10, 1)
    t_ent = redondo(rng, -40, -10, 5)
    frac = redondo(rng, 0.2, 0.6, 0.05)
    p = g * (t_bat - t_ent)
    enun = (f"La batería de un CubeSat se une al resto por una conductancia "
            f"total de {con(g, 'W/K', 3)}. En el caso frío el resto está "
            f"a {es(t_ent, 0)} °C y la batería debe quedarse a {t_bat:g} °C. a) "
            "¿Qué potencia de calentador hace falta en régimen "
            "estacionario? b) Si el calentador se dimensiona al doble y "
            f"está encendido un {es(100 * frac, 0)} % del tiempo, ¿qué "
            "energía consume por órbita de 95 min? c) ¿Cómo reducirías "
            "ese consumo?")
    sol = (f"a) P = G·ΔT = {con(p, 'W', 2)}. b) "
           f"{con(2 * p * frac * 95 / 60, 'Wh', 2)}. c) Aislando la "
           "batería (menor G: soportes aislantes, acabado de baja "
           "emisividad) o subiendo la temperatura de su entorno.")
    return enun, sol


EJERCICIOS = [placa, vista, tau, calentador]
