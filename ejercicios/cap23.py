"""Ejercicios paramétricos del capítulo 23 (proyecto integrador). Cada
función recibe el generador del estudiante y devuelve
(enunciado, solución)."""
from ejercicios.comun import elegir, redondo
from misiones import presupuestos as PR
from misiones.formato import con, es, pc


def masa(rng):
    items = [("plataforma", redondo(rng, 1.0, 2.5, 0.1), "existente"),
             ("actitud", redondo(rng, 0.2, 0.8, 0.05), "cambios menores"),
             ("carga útil", redondo(rng, 0.5, 2.5, 0.1), "nuevo")]
    lim = elegir(rng, [4.0, 6.0])
    nom, mad = PR.con_madurez(items)
    mg = PR.margen_disponible(lim, mad)
    enun = ("Un CubeSat lleva " + ", ".join(
        f"{n} de {es(v, 2)} kg ({m})" for n, v, m in items) +
        f". El límite es {es(lim, 2)} kg. a) Calcula la masa con los "
        "márgenes de madurez de la ESA (5, 10 y 20 %). b) Calcula el "
        "margen disponible. c) ¿Cumple el margen de sistema del 20 %?")
    sol = (f"a) {con(nom, 'kg', 2)} nominal; {con(mad, 'kg', 3)} con "
           f"madurez. b) ({es(lim, 2)} − {es(mad, 3)})/{es(mad, 3)} = "
           f"{pc(mg, 1)}. c) {'Sí' if mg >= 0.2 else 'No'}.")
    return enun, sol


def enlace(rng):
    f = elegir(rng, [145.9e6, 437.0e6, 2.2e9])
    d = redondo(rng, 600, 2500, 50)
    p = elegir(rng, [0.5, 1.0, 2.0])
    g = elegir(rng, [6.0, 12.0, 18.0])
    tasa = elegir(rng, [1200, 9600, 38400])
    e = PR.enlace(p, 0.0, g, d, f, 500.0, tasa, 6.0, 10.0)
    enun = (f"Un CubeSat transmite {es(p, 1)} W con una antena de 0 dBi "
            f"a {es(f / 1e6, 1)} MHz y {tasa} bit/s hacia una estación "
            f"de {es(g, 0)} dBi a {es(d, 0)} km. Las pérdidas de "
            "cableado, apuntado, polarización y atmósfera suman 6 dB; "
            "la temperatura de sistema es 500 K y la Eb/N0 necesaria, "
            "10 dB. a) Calcula la pérdida de espacio libre. b) Calcula "
            "la Eb/N0 recibida. c) ¿Qué margen queda?")
    sol = (f"a) 20·log₁₀(4πd/λ) = {con(e['lfs_db'], 'dB', 1)}. "
           f"b) {con(e['eb_n0_db'], 'dB', 1)}. "
           f"c) {con(e['margen_db'], 'dB', 1)}.")
    return enun, sol


def descarga(rng):
    p = redondo(rng, 1.5, 8.0, 0.5)
    t = redondo(rng, 30.0, 36.0, 0.5)
    cap = elegir(rng, [10.0, 20.0, 30.0, 40.0])
    dod = PR.profundidad_descarga(p, t * 60, cap)
    enun = (f"En eclipse, un CubeSat consume {es(p, 1)} W durante "
            f"{es(t, 1)} min con una batería de {es(cap, 0)} Wh y un "
            "rendimiento de descarga de 0,95. a) ¿Qué energía saca de la "
            "batería? b) ¿Qué profundidad de descarga supone? c) ¿Cumple "
            "un límite del 20 %?")
    sol = (f"a) {con(p * t / 60 / 0.95, 'Wh', 2)}. b) {pc(dod, 1)}. "
           f"c) {'Sí' if dod <= 0.2 else 'No'}.")
    return enun, sol


def imagenes(rng):
    cap = redondo(rng, 400, 3000, 50)
    hk = redondo(rng, 20, 120, 10)
    img = redondo(rng, 100, 1000, 50)
    n = (cap / 1.2 - hk) / img
    enun = (f"La estación puede bajar {cap:g} kB al día; la telemetría "
            f"de mantenimiento ocupa {hk:g} kB al día y cada imagen "
            f"{img:g} kB. Con un margen de datos del 20 %: a) ¿cuántas "
            "imágenes al día caben? b) ¿Qué margen queda con ese número "
            "entero? c) ¿Qué harías para bajar una más?")
    k = max(int(n), 0)
    mg = PR.margen_disponible(cap, hk + k * img)
    sol = (f"a) (C/1,2 − HK)/imagen = {es(n, 2)}: {k}. b) "
           f"{pc(mg, 0)}. c) Comprimir, otra estación o más tasa.")
    return enun, sol


EJERCICIOS = [masa, enlace, descarga, imagenes]
