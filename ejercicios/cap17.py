"""Ejercicios paramétricos del capítulo 17 (protocolos). Cada función
recibe el generador del estudiante y devuelve (enunciado, solución)."""
from ejercicios.comun import elegir, redondo
from misiones import enlace as E
from misiones import protocolos as P
from misiones.formato import es, pc


def _cien(x):
    import math
    e = math.floor(math.log10(x))
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{es(x / 10 ** e, 2)}·10{sup}"


def _hex(b):
    return " ".join(f"{x:02X}" for x in b)


def cabecera(rng):
    apid = int(rng.integers(1, 2048))
    cont = int(rng.integers(0, 16384))
    n = int(rng.integers(1, 200))
    tc = bool(rng.integers(0, 2))
    p = P.paquete_ccsds(apid, cont, bytes(n), tc=tc)
    enun = (f"Escribe en hexadecimal la cabecera primaria de un paquete "
            f"espacial CCSDS de {'telecomando' if tc else 'telemetría'}"
            f", sin cabecera secundaria, con APID {apid}, contador de "
            f"secuencia {cont}, paquete no segmentado y {n} octetos de "
            "datos.")
    sol = (f"{_hex(p[:6])}. Versión 0, tipo {int(tc)}, APID "
           f"0x{apid:03X}, indicadores 11, longitud {n} − 1 = {n - 1}.")
    return enun, sol


def relleno(rng):
    datos = bytes([elegir(rng, [0xFF, 0x7E, 0xFC, 0x3F, 0xF8, 0x1F]),
                   int(rng.integers(0, 256))])
    bits = P.a_bits(datos)
    out = P.rellenar(bits)
    enun = (f"Los octetos {_hex(datos)} se transmiten en una trama "
            "HDLC, con el bit menos significativo de cada octeto "
            "primero. a) Escribe los 16 bits en orden de transmisión. "
            "b) Aplica el relleno de bits (un 0 tras cinco unos "
            "seguidos). c) ¿Cuántos bits de relleno se añaden?")
    sol = (f"a) {''.join(map(str, bits))}. b) "
           f"{''.join(map(str, out))}. c) {len(out) - len(bits)}.")
    return enun, sol


def tramas(rng):
    e = redondo(rng, 9, 15, 0.5)
    n = elegir(rng, [256, 512, 1024, 2048])
    p = E.ber_fsk_nc(e)
    pt = (1 - p) ** n
    enun = (f"Un enlace FSK no coherente funciona a Eb/N₀ = {es(e, 1)} "
            f"dB y envía tramas de {n} bits. a) Calcula la BER. "
            "b) Calcula la probabilidad de recibir una trama entera "
            "(sin código corrector). c) ¿Cuántas tramas de cada 100 se "
            "pierden?")
    sol = (f"a) ½·exp(−Eb/(2N₀)) = {_cien(p)}. b) (1 − p)ⁿ = "
           f"{pc(pt, 2)}. c) unas {es(100 * (1 - pt), 1)}.")
    return enun, sol


def repeticion(rng):
    ultimo = int(rng.integers(100, 1000))
    conts = [ultimo + int(d) for d in rng.integers(-3, 80, 4)]
    clave = b"clave-de-ejemplo"
    res, u = [], ultimo
    for c in conts:
        tc = P.tc_firmar(clave, c, b"ENCENDER")
        ok, motivo, _ = P.tc_verificar(clave, tc, u)
        res.append(f"{c}: {motivo}")
        if ok:
            u = c
    enun = (f"El satélite aceptó por última vez el telecomando con "
            f"contador {ultimo}, con una ventana de 64. Llegan, en este "
            f"orden y con la MAC correcta, los contadores "
            f"{', '.join(map(str, conts))}. ¿Cuáles acepta y por qué?")
    sol = "; ".join(res) + "."
    return enun, sol


EJERCICIOS = [cabecera, relleno, tramas, repeticion]
