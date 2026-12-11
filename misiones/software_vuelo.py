"""Software de vuelo: máquina de estados de modos con FDIR, paquetes
de telecomando y telemetría (cabecera CCSDS y CRC), y planificación de
tareas de tiempo real.

Fuentes (investigacion/fuentes-verificadas.md):
- CCSDS 133.0-B-2, Space Packet Protocol (junio de 2020): cabecera
  primaria de 6 octetos (versión 3 bits, tipo 1, cabecera secundaria
  1, APID 11, banderas de secuencia 2, contador 14, longitud de datos
  16 = octetos de datos − 1).
- CRC-16 con polinomio x¹⁶ + x¹² + x⁵ + 1 y registro inicial 0xFFFF
  (CRC-CCITT): según la documentación de Yamcs [S], el de las tramas
  CCSDS de TM y TC. Vector de prueba: «123456789» → 0x29B1.
- Liu, C. L. y Layland, J. W. (1973). «Scheduling algorithms for
  multiprogramming in a hard-real-time environment». J. ACM 20(1),
  46-61. doi:10.1145/321738.321743: cota n(2^(1/n) − 1).
Los umbrales y consumos de la máquina de estados son HIPÓTESIS de
un 3U del libro, no de una misión real.
"""
import math
from dataclasses import dataclass, field

from misiones.protocolos import crc16_ccitt  # noqa: F401  (CRC de la CCSDS)

# ---------------------------------------------------------------
# Paquetes
# ---------------------------------------------------------------


def paquete(apid, secuencia, datos: bytes, telecomando=True):
    """Space Packet con cabecera primaria CCSDS y CRC-16 al final de
    los datos (el CRC dentro del paquete es una opción de la misión)."""
    cuerpo = datos + b"\x00\x00"
    cab = ((0 << 13) | (int(telecomando) << 12) | (0 << 11)
           | (apid & 0x7FF))
    sec = (0b11 << 14) | (secuencia & 0x3FFF)    # paquete no partido
    pkt = (cab.to_bytes(2, "big") + sec.to_bytes(2, "big")
           + (len(cuerpo) - 1).to_bytes(2, "big") + datos)
    return pkt + crc16_ccitt(pkt).to_bytes(2, "big")


def leer_paquete(pkt: bytes):
    """Devuelve un diccionario con la cabecera y los datos, o lanza
    ValueError si la longitud o el CRC no cuadran."""
    if len(pkt) < 8:
        raise ValueError("paquete corto")
    cab = int.from_bytes(pkt[0:2], "big")
    sec = int.from_bytes(pkt[2:4], "big")
    lon = int.from_bytes(pkt[4:6], "big") + 1
    if len(pkt) != 6 + lon:
        raise ValueError("longitud")
    if crc16_ccitt(pkt[:-2]) != int.from_bytes(pkt[-2:], "big"):
        raise ValueError("CRC")
    return {"version": cab >> 13, "tc": bool(cab >> 12 & 1),
            "apid": cab & 0x7FF, "secuencia": sec & 0x3FFF,
            "datos": pkt[6:-2]}


# ---------------------------------------------------------------
# Planificación de tiempo real
# ---------------------------------------------------------------


def utilizacion(tareas):
    """tareas: lista de (C, T) en las mismas unidades."""
    return sum(c / t for c, t in tareas)


def cota_liu_layland(n):
    return n * (2 ** (1 / n) - 1)


def tiempo_respuesta(tareas, i, iter_max=100):
    """Peor tiempo de respuesta de la tarea i con prioridades fijas
    por periodo (las de índice menor, más prioritarias):
    R = Cᵢ + Σⱼ<ᵢ ⌈R/Tⱼ⌉·Cⱼ, iterado hasta que no cambia."""
    c, t = tareas[i]
    r = c
    for _ in range(iter_max):
        nuevo = c + sum(math.ceil(r / tj) * cj for cj, tj in tareas[:i])
        if nuevo == r:
            return r
        if nuevo > t:
            return math.inf
        r = nuevo
    return math.inf


# ---------------------------------------------------------------
# Máquina de estados de modos con FDIR
# ---------------------------------------------------------------
MODOS = ("ARRANQUE", "DESPLIEGUE", "ESTABILIZACION", "NOMINAL",
         "CARGA_UTIL", "SEGURO")

# Hipótesis del 3U del libro
CONSUMO_W = {"ARRANQUE": 0.4, "DESPLIEGUE": 2.0, "ESTABILIZACION": 1.5,
             "NOMINAL": 1.8, "CARGA_UTIL": 8.0, "SEGURO": 0.8}
SILENCIO_S = 30 * 60          # silencio tras la separación
SOC_SEGURO, SOC_SALIDA = 0.30, 0.60   # histéresis del modo seguro
SOC_CARGA = 0.70              # mínimo para encender la carga útil
GIRO_OK = 1.0                 # °/s: fin de la estabilización
SIN_CONTACTO_S = 72 * 3600    # sin telecomandos: reinicio de la radio


@dataclass
class Estado:
    modo: str = "ARRANQUE"
    t_modo: float = 0.0
    antenas: bool = False
    intentos_despliegue: int = 0
    reinicios_radio: int = 0
    ultimo_tc: float = 0.0
    eventos: list = field(default_factory=list)


def paso(e: Estado, t: float, tm: dict, tc: str | None = None):
    """Un ciclo de la máquina de estados. tm: telemetría con soc (0-1),
    giro (°/s), antena_ok (bool), sobrecorriente (bool), mag_ok
    (bool). tc: telecomando de tierra o None. Devuelve el modo."""
    def a(nuevo, motivo):
        if nuevo != e.modo:
            e.eventos.append((t, e.modo, nuevo, motivo))
            e.modo, e.t_modo = nuevo, t

    if tc is not None:
        e.ultimo_tc = t
    # FDIR: reglas que valen en cualquier modo (salvo el arranque)
    if e.modo != "ARRANQUE":
        if tm["sobrecorriente"]:
            a("SEGURO", "sobrecorriente")
            return e.modo
        if tm["soc"] < SOC_SEGURO:
            a("SEGURO", "batería baja")
            return e.modo
        if t - e.ultimo_tc > SIN_CONTACTO_S:
            e.reinicios_radio += 1
            e.ultimo_tc = t
            e.eventos.append((t, e.modo, e.modo, "reinicio de radio"))
    # transiciones propias de cada modo
    if e.modo == "ARRANQUE":
        if t >= SILENCIO_S:
            a("DESPLIEGUE", "fin del silencio")
    elif e.modo == "DESPLIEGUE":
        if tm["antena_ok"]:
            e.antenas = True
            a("ESTABILIZACION", "antenas desplegadas")
        elif t - e.t_modo > 600:
            e.intentos_despliegue += 1
            e.t_modo = t
            if e.intentos_despliegue >= 3:
                a("ESTABILIZACION", "despliegue no confirmado")
    elif e.modo == "ESTABILIZACION":
        if not tm["mag_ok"]:
            a("SEGURO", "magnetómetro fuera de rango")
        elif tm["giro"] < GIRO_OK:
            a("NOMINAL", "giro estabilizado")
    elif e.modo == "NOMINAL":
        if tc == "CARGA_UTIL" and tm["soc"] >= SOC_CARGA:
            a("CARGA_UTIL", "telecomando")
    elif e.modo == "CARGA_UTIL":
        if tc == "FIN_CARGA" or tm["soc"] < SOC_CARGA - 0.1:
            a("NOMINAL", "fin de carga útil")
    elif e.modo == "SEGURO":
        if (tc == "SALIR_SEGURO" and tm["soc"] >= SOC_SALIDA
                and not tm["sobrecorriente"] and tm["mag_ok"]):
            a("NOMINAL", "telecomando de salida")
    return e.modo
