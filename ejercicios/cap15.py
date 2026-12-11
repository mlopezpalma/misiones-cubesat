"""Ejercicios paramétricos del capítulo 15 (software de vuelo). Cada
función recibe el generador del estudiante y devuelve (enunciado,
solución). Las soluciones se calculan con misiones.software_vuelo."""
import math

from ejercicios.comun import elegir, redondo
from misiones import software_vuelo as SV
from misiones.formato import es


def planificacion(rng):
    c1 = int(redondo(rng, 5, 20, 1))
    c2 = int(redondo(rng, 20, 120, 10))
    c3 = int(redondo(rng, 100, 900, 50))
    tareas = [(c1, 100), (c2, 1000), (c3, 5000)]
    u = SV.utilizacion(tareas)
    rs = [SV.tiempo_respuesta(tareas, i) for i in range(3)]
    enun = (f"Tres tareas con prioridad fija por periodo: control de "
            f"actitud (C = {c1} ms, T = 100 ms), telemetría (C = {c2} ms, "
            f"T = 1000 ms) y carga útil (C = {c3} ms, T = 5000 ms). "
            "a) Calcula la utilización y compárala con la cota de Liu "
            "y Layland para tres tareas. b) Calcula el peor tiempo de "
            "respuesta de cada una. c) ¿Cumplen todas su plazo?")
    sol = (f"a) U = {es(100 * u, 1)} %; cota "
           f"{es(100 * SV.cota_liu_layland(3), 1)} %. b) "
           + ", ".join(f"{es(x, 0)} ms" for x in rs)
           + ". c) Sí: cada tiempo de respuesta es menor que su "
           "periodo.")
    return enun, sol


def crc(rng):
    n = int(rng.integers(3, 7))
    datos = bytes(int(x) for x in rng.integers(0, 256, n))
    c = SV.crc16_ccitt(datos)
    enun = ("Calcula el CRC-16 (polinomio x¹⁶ + x¹² + x⁵ + 1, registro "
            "inicial 0xFFFF, sin inversión final) de los octetos "
            + " ".join(f"{b:02X}" for b in datos)
            + ". Comprueba antes tu implementación con «123456789», "
            "que debe dar 0x29B1.")
    sol = f"0x{c:04X}."
    return enun, sol


def cabecera(rng):
    apid = int(rng.integers(1, 2047))
    sec = int(rng.integers(0, 16383))
    n = int(rng.integers(1, 9))
    tc = elegir(rng, [True, False])
    pkt = SV.paquete(apid, sec, bytes(n), tc)
    enun = (f"Escribe en hexadecimal la cabecera primaria CCSDS (6 "
            f"octetos) de un paquete de {'telecomando' if tc else 'telemetría'} "
            f"con APID {apid}, contador de secuencia {sec}, paquete no "
            f"partido y {n} octetos de datos más 2 de CRC.")
    sol = " ".join(f"{b:02X}" for b in pkt[:6]) + "."
    return enun, sol


def histeresis(rng):
    bat = redondo(rng, 10, 40, 5)
    p_seg = redondo(rng, 0.5, 1.2, 0.1)
    p_gen = redondo(rng, 3.0, 8.0, 0.5)
    f = redondo(rng, 0.30, 0.40, 0.01)
    neto = p_gen * (1 - f) - p_seg
    h = bat * (SV.SOC_SALIDA - SV.SOC_SEGURO) / neto
    enun = (f"Un 3U entra en modo seguro con la batería ({es(bat, 0)} Wh) "
            f"al 30 % y solo puede salir al 60 %. En modo seguro consume "
            f"{es(p_seg, 1)} W; sus paneles dan {es(p_gen, 1)} W al sol y "
            f"pasa en eclipse el {es(100 * f, 0)} % de la órbita. a) ¿Qué "
            "potencia neta media le queda? b) ¿Cuánto tarda en poder "
            "salir? c) ¿Para qué sirve la histéresis?")
    sol = (f"a) {es(neto, 2)} W. b) {es(h, 1)} h. c) Sin histéresis, "
           "entraría y saldría del modo seguro en cada órbita.")
    return enun, sol


EJERCICIOS = [planificacion, crc, cabecera, histeresis]
