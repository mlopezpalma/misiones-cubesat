"""Protocolos del enlace: AX.25 sobre AFSK, paquetes CCSDS, código
convolucional con Viterbi y autenticación de telecomandos.

Fuentes (investigacion/fuentes-verificadas.md):
- AX.25 Link Access Protocol for Amateur Packet Radio, v2.2 (TAPR,
  revisión del 11 de noviembre de 1997): direcciones de 7 octetos con
  los caracteres desplazados un bit, trama UI (control 0x03, PID 0xF0),
  bandera 0x7E, relleno de bits tras cinco unos y FCS de 16 bits
  (CRC-CCITT reflejado, valor inicial y final 0xFFFF, octeto bajo
  primero). La FCS se comprueba con el valor estándar de «123456789»
  (0x906E).
- Tonos de AFSK a 1200 bit/s: 1200 Hz (marca) y 2200 Hz (espacio), como
  el decodificador afsk1200_ax25 de gr-satnogs (Libre Space
  Foundation). Codificación NRZI: un 0 cambia de tono, un 1 no.
- CCSDS 133.0-B-2 (junio de 2020), Space Packet Protocol: cabecera
  primaria de 6 octetos (versión, tipo, indicador de cabecera
  secundaria, APID de 11 bits, indicadores de secuencia, contador de 14
  bits y longitud de datos menos uno).
- CCSDS 131.0-B-6 (abril de 2026), § 4.3: código convolucional de
  razón 1/2 y longitud de restricción 7, G1 = 171 y G2 = 133 en octal,
  con la salida de G2 invertida; marcador de sincronismo 1ACFFC1D.
- CRC-16 de las tramas de telecomando CCSDS (polinomio 0x1021, valor
  inicial 0xFFFF, sin reflejar; comprobación 0x29B1).
- HMAC: RFC 2104 (1997); HMAC-SHA-256: RFC 4231 (2005). El libro usa
  HMAC por estar en la biblioteca estándar de Python; el estándar de
  seguridad de la CCSDS es SDLS (355.0-B-2), con los algoritmos de
  352.0-B-2.
"""
import hashlib
import hmac
import math
import struct

import numpy as np

FLAG = 0x7E
MARCA, ESPACIO, BAUDIOS = 1200.0, 2200.0, 1200.0
ASM_CCSDS = bytes.fromhex("1ACFFC1D")


# ------------------------------------------------------------- CRC
def crc16_x25(datos: bytes) -> int:
    """FCS de AX.25/HDLC: CRC-CCITT reflejado (0x8408), inicial y final
    0xFFFF."""
    crc = 0xFFFF
    for b in datos:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0x8408 if crc & 1 else crc >> 1
    return crc ^ 0xFFFF


def crc16_ccitt(datos: bytes) -> int:
    """CRC de las tramas de telecomando CCSDS: 0x1021, inicial 0xFFFF,
    sin reflejar ni invertir."""
    crc = 0xFFFF
    for b in datos:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else crc << 1
            crc &= 0xFFFF
    return crc


# ------------------------------------------------------------- AX.25
def direccion(indicativo: str, ssid: int = 0, ultima=False) -> bytes:
    """Campo de dirección AX.25: 6 caracteres desplazados un bit y el
    octeto de SSID (0b011SSSSx, x = 1 en la última dirección)."""
    t = indicativo.upper().ljust(6)[:6]
    return (bytes(ord(c) << 1 for c in t)
            + bytes([0x60 | (ssid & 0x0F) << 1 | int(ultima)]))


def trama_ui(destino, origen, info: bytes) -> bytes:
    """Trama UI de AX.25 sin banderas: direcciones, control, PID, datos
    y FCS (octeto bajo primero)."""
    cuerpo = (direccion(*destino) + direccion(*origen, ultima=True)
              + bytes([0x03, 0xF0]) + info)
    return cuerpo + struct.pack("<H", crc16_x25(cuerpo))


def leer_trama(t: bytes):
    """Separa una trama UI (sin banderas). Devuelve None si la FCS no
    cuadra."""
    if len(t) < 18 or crc16_x25(t[:-2]) != struct.unpack("<H",
                                                       t[-2:])[0]:
        return None
    def ind(b):
        return ("".join(chr(c >> 1) for c in b[:6]).strip(),
                (b[6] >> 1) & 0x0F)
    return {"destino": ind(t[0:7]), "origen": ind(t[7:14]),
            "control": t[14], "pid": t[15], "info": t[16:-2]}


def a_bits(datos: bytes):
    """Bits de cada octeto, el menos significativo primero (HDLC)."""
    return [(b >> i) & 1 for b in datos for i in range(8)]


def de_bits(bits):
    return bytes(sum(b << i for i, b in enumerate(bits[k:k + 8]))
                 for k in range(0, len(bits) - 7, 8))


def rellenar(bits):
    """Inserta un 0 tras cada cinco unos seguidos: así el dato nunca
    imita la bandera 01111110."""
    out, n = [], 0
    for b in bits:
        out.append(b)
        n = n + 1 if b else 0
        if n == 5:
            out.append(0)
            n = 0
    return out


def quitar_relleno(bits):
    out, n, i = [], 0, 0
    while i < len(bits):
        b = bits[i]
        out.append(b)
        n = n + 1 if b else 0
        if n == 5:
            i += 1            # el 0 de relleno
            n = 0
        i += 1
    return out


def hdlc(tramas, preambulo=40):
    """Bits a transmitir: banderas, tramas con relleno y banderas."""
    bandera = a_bits(bytes([FLAG]))
    bits = bandera * preambulo
    for t in tramas:
        bits += rellenar(a_bits(t)) + bandera * 3
    return bits


def nrzi(bits, nivel=1):
    """NRZI: un 0 cambia el nivel, un 1 lo mantiene."""
    out = []
    for b in bits:
        if b == 0:
            nivel ^= 1
        out.append(nivel)
    return out


def de_nrzi(niveles, previo=1):
    out = []
    for n in niveles:
        out.append(1 if n == previo else 0)
        previo = n
    return out


# ------------------------------------------------------------- AFSK
def afsk(niveles, fs=19200.0):
    """Audio AFSK de fase continua: nivel 1 → marca, 0 → espacio."""
    spb = fs / BAUDIOS
    n = int(round(len(niveles) * spb))
    idx = np.minimum((np.arange(n) / spb).astype(int), len(niveles) - 1)
    f = np.where(np.asarray(niveles)[idx] == 1, MARCA, ESPACIO)
    return np.sin(2 * np.pi * np.cumsum(f) / fs)


def discriminador(x, fs=19200.0):
    """Energía en la marca menos energía en el espacio, en una ventana
    de un bit (correlador no coherente: no necesita la fase)."""
    spb = int(round(fs / BAUDIOS))
    t = np.arange(len(x)) / fs
    v = np.ones(spb)
    def energia(f):
        i = np.convolve(x * np.cos(2 * np.pi * f * t), v, "same")
        q = np.convolve(x * np.sin(2 * np.pi * f * t), v, "same")
        return i * i + q * q
    return energia(MARCA) - energia(ESPACIO)


def muestrear(d, fs=19200.0, ganancia=0.25):
    """Recupera el reloj de símbolo con un lazo digital: avanza una fase
    de un bit por muestra y la corrige en cada cambio de signo, para
    muestrear en el centro de cada bit."""
    spb = fs / BAUDIOS
    s = (d > 0).astype(int)
    fase, out = 0.0, []
    for k in range(1, len(s)):
        if s[k] != s[k - 1]:            # transición: debe caer en 0
            err = fase if fase < spb / 2 else fase - spb
            fase -= ganancia * err
        fase += 1.0
        if fase >= spb:
            fase -= spb
        if abs(fase - spb / 2) < 0.5:
            out.append(int(s[k]))
    return out


def buscar_tramas(bits):
    """Tramas entre banderas, sin relleno, con su FCS correcta o no."""
    patron = [0, 1, 1, 1, 1, 1, 1, 0]
    pos = [i for i in range(len(bits) - 7) if bits[i:i + 8] == patron]
    tramas = []
    for a, b in zip(pos, pos[1:]):
        trozo = bits[a + 8:b]
        if len(trozo) < 136:          # 17 octetos con relleno
            continue
        datos = quitar_relleno(trozo)
        if len(datos) % 8:
            continue
        tramas.append(de_bits(datos))
    return tramas


def demodular(x, fs=19200.0):
    """Del audio a las tramas AX.25 válidas (FCS correcta)."""
    bits = de_nrzi(muestrear(discriminador(x, fs), fs))
    return [t for t in map(leer_trama, buscar_tramas(bits)) if t]


# ------------------------------------------------- paquetes CCSDS
def paquete_ccsds(apid, contador, datos: bytes, tc=False):
    """Paquete espacial CCSDS (133.0-B-2) con cabecera primaria."""
    w1 = (0 << 13) | (int(tc) << 12) | (0 << 11) | (apid & 0x7FF)
    w2 = (0b11 << 14) | (contador & 0x3FFF)
    return struct.pack(">HHH", w1, w2, len(datos) - 1) + datos


def leer_paquete(p: bytes):
    w1, w2, ln = struct.unpack(">HHH", p[:6])
    return {"version": w1 >> 13, "tc": (w1 >> 12) & 1,
            "apid": w1 & 0x7FF, "secuencia": w2 >> 14,
            "contador": w2 & 0x3FFF, "datos": p[6:6 + ln + 1]}


# Telemetría de ejemplo del libro (formato INVENTADO para el lab.)
FORMATO_TM = ">HHhhhhBB"
CAMPOS_TM = ("arranques_s", "v_bat_mv", "i_bat_ma", "t_bat_dc",
             "t_obc_dc", "t_panel_dc", "modo", "reinicios")


def tm_a_bytes(valores: dict) -> bytes:
    return struct.pack(FORMATO_TM, *(valores[c] for c in CAMPOS_TM))


def tm_de_bytes(b: bytes) -> dict:
    return dict(zip(CAMPOS_TM, struct.unpack(FORMATO_TM, b)))


# ------------------------------------- código convolucional (K = 7)
G1, G2 = 0o171, 0o133           # 1111001 y 1011011, entrada a la izq.
K = 7
_M1, _M2 = 0b1001111, 0b1101101   # los mismos, entrada en el bit 0
_NE = 1 << (K - 1)                       # 64 estados


def _paridad(x):
    return bin(x).count("1") & 1


def codificar_conv(bits):
    """Codificador de la CCSDS: razón 1/2, K = 7, salida de G2
    invertida. El registro empieza a cero y se vacía con K − 1 ceros."""
    reg, out = 0, []
    for b in list(bits) + [0] * (K - 1):
        reg = ((reg << 1) | b) & 0x7F
        out += [_paridad(reg & _M1), 1 - _paridad(reg & _M2)]
    return out


# tablas del trellis: estado = últimos 6 bits; entrada b
_SAL = np.zeros((_NE, 2, 2), dtype=np.int8)
for _s in range(_NE):
    for _b in (0, 1):
        _r = ((_s << 1) | _b) & 0x7F
        _SAL[_s, _b] = (_paridad(_r & _M1), 1 - _paridad(_r & _M2))


def viterbi(simbolos):
    """Decodificador de Viterbi de decisión dura (distancia de Hamming).
    Devuelve los bits de información (sin la cola)."""
    y = np.asarray(simbolos, dtype=np.int8).reshape(-1, 2)
    n = len(y)
    met = np.full(_NE, 10 ** 6, dtype=np.int64)
    met[0] = 0
    prev_est = np.zeros((n, _NE), dtype=np.int16)
    estados = np.arange(_NE)
    # cada estado nuevo s' = ((s << 1) | b) & 63 tiene dos predecesores
    pred = np.stack([(estados >> 1), (estados >> 1) | 32], axis=1)
    bit_de = estados & 1
    for k in range(n):
        cand = np.empty((_NE, 2), dtype=np.int64)
        for j in (0, 1):
            p = pred[:, j]
            sal = _SAL[p, bit_de]
            d = (sal[:, 0] != y[k, 0]).astype(np.int64) + \
                (sal[:, 1] != y[k, 1])
            cand[:, j] = met[p] + d
        elige = np.argmin(cand, axis=1)
        met = cand[estados, elige]
        prev_est[k] = pred[estados, elige]
    s = 0                                   # la cola deja el estado 0
    bits = np.zeros(n, dtype=np.int8)
    for k in range(n - 1, -1, -1):
        bits[k] = s & 1
        s = prev_est[k, s]
    return bits[:n - (K - 1)].tolist()


def ber_bpsk_simulada(bits, ebn0_db, rng, codificado=False):
    """BER por Monte Carlo: BPSK con ruido gaussiano y decisión dura.
    Con código de razón 1/2, cada símbolo lleva la mitad de energía."""
    tx = codificar_conv(bits) if codificado else list(bits)
    r = 0.5 if codificado else 1.0
    esn0 = 10 ** (ebn0_db / 10) * r
    x = 1 - 2 * np.asarray(tx, dtype=float)
    y = x + rng.normal(size=len(x)) / math.sqrt(2 * esn0)
    dura = (y < 0).astype(int).tolist()
    dec = viterbi(dura) if codificado else dura
    return float(np.mean(np.asarray(dec) != np.asarray(bits)))


# ------------------------------------- telecomandos autenticados
def tc_firmar(clave: bytes, contador: int, orden: bytes, n_mac=16):
    """Telecomando = contador (4 octetos) + orden + MAC truncada.
    El contador impide repetir una orden grabada (ataque de
    repetición); la MAC impide inventarla o modificarla."""
    msg = struct.pack(">I", contador) + orden
    mac = hmac.new(clave, msg, hashlib.sha256).digest()[:n_mac]
    return msg + mac


def tc_verificar(clave: bytes, tc: bytes, ultimo: int, ventana=64,
                 n_mac=16):
    """Devuelve (aceptado, motivo, contador). Acepta si la MAC cuadra y
    el contador es mayor que el último aceptado, dentro de la
    ventana."""
    msg, mac = tc[:-n_mac], tc[-n_mac:]
    bueno = hmac.new(clave, msg, hashlib.sha256).digest()[:n_mac]
    cont = struct.unpack(">I", msg[:4])[0]
    if not hmac.compare_digest(mac, bueno):
        return False, "MAC incorrecta", cont
    if cont <= ultimo:
        return False, "repetido", cont
    if cont > ultimo + ventana:
        return False, "fuera de ventana", cont
    return True, "aceptado", cont
