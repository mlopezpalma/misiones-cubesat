"""Ejercicios paramétricos del capítulo 18 (cargas útiles). Cada
función recibe el generador del estudiante y devuelve (enunciado,
solución)."""
from ejercicios.comun import elegir, redondo
from misiones import carga_util as C
from misiones.formato import con, es, pc


def resolucion(rng):
    h = redondo(rng, 400, 650, 25)
    p = elegir(rng, [3.45, 4.5, 5.5, 7.4])
    g = elegir(rng, [3.0, 5.0, 10.0, 20.0])
    n = elegir(rng, [2048, 4096])
    f = C.focal_para(h, p, g)
    enun = (f"Una cámara a {h:g} km tiene un detector de {n} × {n} "
            f"píxeles de {es(p, 2)} µm. a) ¿Qué focal da una GSD de "
            f"{es(g, 0)} m en el nadir? b) ¿Qué franja cubre? c) ¿Cuánto "
            "tiempo puede integrar sin que la escena se mueva más de un "
            "píxel?")
    sol = (f"a) f = h·p/GSD = {con(f, 'mm', 0)}. b) {n} · GSD = "
           f"{con(C.franja(h, n, p, f), 'km', 1)}. c) GSD/v_suelo = "
           f"{con(C.t_integracion_max(h, g) * 1e3, 'ms', 2)}.")
    return enun, sol


def difraccion(rng):
    h = redondo(rng, 400, 650, 25)
    g = elegir(rng, [2.0, 3.0, 5.0, 8.0])
    lam = elegir(rng, [0.55, 0.65, 0.85])
    dmin = 1.22 * lam * 1e-6 * h * 1e3 / g * 1e3
    enun = (f"Quieres que el radio del disco de Airy en el suelo no "
            f"supere {es(g, 0)} m a {h:g} km y λ = {es(lam, 2)} µm. "
            "a) ¿Qué diámetro mínimo de apertura necesitas? b) ¿Cabe "
            "en un 3U, cuya sección útil es de unos 9 cm?")
    sol = (f"a) D ≥ 1,22·λ·h/r = {con(dmin, 'mm', 0)}. b) "
           f"{'Sí' if dmin <= 90 else 'No'}: "
           f"{'cabe' if dmin <= 90 else 'hace falta un 6U o un 12U'}.")
    return enun, sol


def ruido(rng):
    n = int(redondo(rng, 200, 20000, 100))
    sl = redondo(rng, 5, 30, 1)
    s = float(C.snr(n, sl))
    enun = (f"Un píxel recoge {n} electrones; el detector tiene un ruido "
            f"de lectura de {sl:g} electrones. a) Calcula la SNR. b) "
            "¿Cuál sería con solo ruido de disparo? c) ¿Qué ruido "
            "domina?")
    dom = "el de disparo" if n > sl ** 2 else "el de lectura"
    sol = (f"a) N/√(N + σ²) = {es(s, 1)}. b) √N = {es(n ** 0.5, 1)}. "
           f"c) {dom} (N = {n} frente a σ² = {sl ** 2:g}).")
    return enun, sol


def colisiones(rng):
    n = int(redondo(rng, 200, 5000, 100))
    per = elegir(rng, [10.0, 180.0])
    p = C.aloha_exito(n, 256 / 9600, per)
    det = C.deteccion_en_paso(p, 600, per)
    enun = (f"Un satélite ve {n} barcos que emiten AIS cada {per:g} s, "
            "con mensajes de 26,7 ms, sin coordinarse entre sí vistos "
            "desde el satélite. a) Calcula el tráfico ofrecido G. b) "
            "Calcula la probabilidad de que un mensaje no choque "
            "(ALOHA). c) ¿Qué probabilidad hay de oír a un barco "
            "concreto en un paso de 10 minutos?")
    sol = (f"a) G = N·τ/T = {es(n * 256 / 9600 / per, 3)}. b) exp(−2G) "
           f"= {pc(p, 2)}. c) 1 − (1 − p) elevado a 600/T = {pc(det, 2)}.")
    return enun, sol


EJERCICIOS = [resolucion, difraccion, ruido, colisiones]
