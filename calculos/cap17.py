"""Capítulo 17 — cifras de «Comunicaciones II: protocolos y estación
terrena».

Tramas AX.25 y paquetes CCSDS (misiones/protocolos.py), ganancia de
codificación (resultados/17_codigo.json), decodificación de la
grabación sintética (resultados/17_decodificar.json) y autenticación
de telecomandos. Imprime un JSON {clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import enlace as E  # noqa: E402
from misiones import protocolos as P  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def cien(x, dec=1):
    """Notación científica del libro: 3,4·10⁻³."""
    e = math.floor(math.log10(abs(x)))
    return f"{es(x / 10 ** e, dec)}·10{str(e).translate(SUP)}"

DATOS = {
    # investigacion/fuentes-verificadas.md
    "ax25_v": "2.2", "ax25_fecha": "11 de noviembre de 1997",
    "ccsds_tm": "132.0-B-3", "ccsds_tc": "232.0-B-4",
    "ccsds_pq": "133.0-B-2", "ccsds_cod": "131.0-B-6",
    "ccsds_tc_cod": "231.0-B-4", "ccsds_sdls": "355.0-B-2",
    "ccsds_usp": "732.1-B-3", "ccsds_cripto": "352.0-B-2",
    "gnuradio_v": "3.10.12.0", "grsat_v": "5.9.0",
    "grsat_fecha": "diciembre de 2025",
    # rtl-sdr.com, precio del 2026-12-10
    "rtlsdr_usd": 47.95, "rtlsdr_solo_usd": 37.95,
}

r = {k: v for k, v in DATOS.items() if isinstance(v, str)}
r["rtlsdr"] = con(DATOS["rtlsdr_usd"], "USD", 2)
r["rtlsdr_solo"] = con(DATOS["rtlsdr_solo_usd"], "USD", 2)


def hexa(b):
    return " ".join(f"{x:02X}" for x in b)


# --- CRC: valores de comprobación ----------------------------------------
r["crc_x25"] = f"0x{P.crc16_x25(b'123456789'):04X}"
r["crc_ccitt"] = f"0x{P.crc16_ccitt(b'123456789'):04X}"
r["asm"] = P.ASM_CCSDS.hex().upper()

# --- direcciones AX.25 ---------------------------------------------------
r["dir_libro"] = hexa(P.direccion("LIBRO", 1, ultima=True))
r["dir_cq"] = hexa(P.direccion("CQ", 0))
r["dir_e1"] = hexa(P.direccion("N0CALL", 5, ultima=True))

# --- relleno de bits -----------------------------------------------------
b = P.a_bits(bytes([0xFF]))
r["rell_ff"] = "".join(map(str, b))
r["rell_ff_out"] = "".join(map(str, P.rellenar(b)))
b2 = P.a_bits(bytes([0x7E]))
r["rell_7e"] = "".join(map(str, b2))
r["rell_7e_out"] = "".join(map(str, P.rellenar(b2)))

# --- un paquete y una trama del laboratorio ------------------------------
tm = {"arranques_s": 3600, "v_bat_mv": 7902, "i_bat_ma": -310,
      "t_bat_dc": 121, "t_obc_dc": 245, "t_panel_dc": -180, "modo": 2,
      "reinicios": 3}
datos = P.tm_a_bytes(tm)
pq = P.paquete_ccsds(0x1A, 0, datos)
tr = P.trama_ui(("CQ", 0), ("LIBRO", 1), pq)
r["tm_bytes"] = str(len(datos))
r["pq_bytes"] = str(len(pq))
r["pq_cab"] = hexa(pq[:6])
r["tr_bytes"] = str(len(tr))
bits_tr = len(P.rellenar(P.a_bits(tr))) + 8      # una bandera
r["tr_bits"] = es(bits_tr, 0)
r["tr_efic"] = pc(len(datos) * 8 / bits_tr, 0)
r["tr_t1200"] = con(bits_tr / 1200 * 1e3, "ms", 0)
r["tr_t9600"] = con(bits_tr / 9600 * 1e3, "ms", 1)
r["preambulo_ms"] = con(40 * 8 / 1200 * 1e3, "ms", 0)

# --- ganancia de codificación --------------------------------------------
C = json.loads((REPO / "resultados/17_codigo.json").read_text())
pts = C["puntos"]


def cruce(clave, objetivo):
    """Eb/N₀ (dB) a la que la BER simulada cruza el objetivo
    (interpolación lineal en log BER entre puntos vecinos)."""
    for a, b in zip(pts, pts[1:]):
        if a[clave] > objetivo >= b[clave] > 0:
            la, lb = math.log10(a[clave]), math.log10(b[clave])
            f = (math.log10(objetivo) - la) / (lb - la)
            return a["ebn0_db"] + f * (b["ebn0_db"] - a["ebn0_db"])
    return float("nan")


e_con = cruce("con_codigo", 1e-3)
e_sin = E.ebn0_requerida(1e-3, "bpsk")
r["cod_nbits"] = es(C["n_bits"], 0)
r["cod_con_1e3"] = con(e_con, "dB", 1)
r["cod_sin_1e3"] = con(e_sin, "dB", 1)
r["cod_ganancia"] = con(e_sin - e_con, "dB", 1)
r["cod_sin_1e5"] = con(E.ebn0_requerida(1e-5, "bpsk"), "dB", 1)
p3 = next(p for p in pts if p["ebn0_db"] == 3.0)
r["cod_3_sin"] = es(p3["sin_codigo"], 3)
r["cod_3_con"] = es(p3["con_codigo"], 3)
p5 = next(p for p in pts if p["ebn0_db"] == 5.0)
r["cod_5_sin"] = cien(p5["sin_codigo"])
r["cod_5_con"] = cien(p5["con_codigo"])
p6 = next(p for p in pts if p["ebn0_db"] == 6.0)
r["cod_6_errores"] = es(p6["con_codigo"] * C["n_bits"], 0)
r["rs_corrige"] = "16"

# --- laboratorio -----------------------------------------------------------
L = json.loads((REPO / "resultados/17_decodificar.json").read_text())
r["lab_dur"] = con(L["duracion_s"], "s", 1)
r["lab_fs"] = es(L["fs"], 0) + " muestras/s"
r["lab_crudas"] = str(L["tramas_entre_banderas"])
r["lab_validas"] = str(L["tramas_validas"])
r["lab_perdida"] = str(8 - L["tramas_validas"])
t0, t1 = L["telemetria"][0], L["telemetria"][-1]
r["lab_v0"] = con(t0["v_bat_mv"] / 1e3, "V", 3)
r["lab_v1"] = con(t1["v_bat_mv"] / 1e3, "V", 3)
r["lab_tp0"] = con(t0["t_panel_dc"] / 10, "°C", 1)
r["lab_tp1"] = con(t1["t_panel_dc"] / 10, "°C", 1)
r["lab_i"] = con(t0["i_bat_ma"], "mA", 0)
r["lab_contadores"] = ", ".join(str(t["contador"])
                                for t in L["telemetria"])
r["lab_nbits"] = es(L["bits_trama"], 0)
bar = {q["ebn0_db"]: q for q in L["barrido"]}
for e in (10.0, 11.0, 12.0, 13.0):
    k = int(e)
    r[f"lab_rec_{k}"] = pc(bar[e]["recibidas"], 0)
    r[f"lab_teo_{k}"] = pc(bar[e]["teoria"], 0)
r["lab_ber_fsk_12"] = cien(E.ber_fsk_nc(12.0))
X = json.loads((REPO / "resultados/17_e11_perdida.json").read_text())
r["e11_perdidas"] = ", ".join(con(f["perdida_db"], "dB", 1) for f in X)
r["e11_media"] = con(np.mean([f["perdida_db"] for f in X]), "dB", 1)
for f in X:
    r[f"e11_ber_{int(f['ebn0_db'])}"] = cien(f["ber"])

# --- tramas perdidas: probabilidad (1 − p)ⁿ --------------------------------
n = L["bits_trama"]
for e in (10.0, 12.0, 14.0):
    p = E.ber_fsk_nc(e)
    r[f"fer_{int(e)}"] = pc(1 - (1 - p) ** n, 1)
    r[f"ber_{int(e)}"] = cien(p)
# ejercicio 7: trama de 2000 bits a 12 dB
r["e7_fer_2000"] = pc(1 - (1 - E.ber_fsk_nc(12.0)) ** 2000, 0)
r["e7_fer_256"] = pc(1 - (1 - E.ber_fsk_nc(12.0)) ** 256, 0)

# --- autenticación -----------------------------------------------------------
r["mac_bits"] = "128"
r["mac_prob"] = "2⁻¹²⁸"
r["mac_intentos"] = cien(2.0 ** 128)
over = 4 + 16
r["tc_sobrecarga"] = str(over)
r["tc_t1200"] = con(over * 8 / 1200 * 1e3, "ms", 0)
r["tc_t9600"] = con(over * 8 / 9600 * 1e3, "ms", 1)

# --- ejercicio 5: eficiencia con 30 octetos de datos ----------------------
for nb in (30, 200):
    t = P.trama_ui(("CQ", 0), ("LIBRO", 1), bytes(nb))
    bt = len(P.rellenar(P.a_bits(t))) + 8
    r[f"e5_{nb}_bits"] = es(bt, 0)
    r[f"e5_{nb}_efic"] = pc(nb * 8 / bt, 0)
    r[f"e5_{nb}_t"] = con(bt / 1200 * 1e3, "ms", 0)
# un paso de 9 minutos a 1200 bit/s con tramas de 200 octetos
paso_s = 9 * 60
t = P.trama_ui(("CQ", 0), ("LIBRO", 1), bytes(200))
bt = len(P.rellenar(P.a_bits(t))) + 8
r["e5_paso_kb"] = con(paso_s * 1200 / bt * 200 / 1e3, "kB", 0)

# --- ejercicio 3: cabecera CCSDS -----------------------------------------
pq3 = P.paquete_ccsds(100, 5, bytes(20))
r["e3_cab"] = hexa(pq3[:6])
pq3b = P.paquete_ccsds(100, 16383, bytes(20))
pq3c = P.paquete_ccsds(100, 16384, bytes(20))
r["e3_cont_max"] = es(16383, 0)
r["e3_vuelta"] = hexa(pq3c[2:4])
r["e3_max_hex"] = hexa(pq3b[2:4])

# --- ejercicio 6: ancho de banda con código ---------------------------------
r["e6_rb"] = "9600 bit/s"
r["e6_rs"] = "19 200 símbolos/s"

# --- distancia libre del código (búsqueda en el enrejado) -------------
def distancia_libre():
    """Peso mínimo de una secuencia que sale del estado 0 con un 1 y
    vuelve a él (código lineal: G2 sin invertir), por Dijkstra."""
    import heapq

    def paso(s, b):
        reg = ((s << 1) | b) & 0x7F
        w = (bin(reg & P._M1).count("1") % 2
             + bin(reg & P._M2).count("1") % 2)
        return reg & 0x3F, w
    s1, w1 = paso(0, 1)
    cola, visto = [(w1, s1)], {}
    while cola:
        w, s = heapq.heappop(cola)
        if s == 0:
            return w
        if visto.get(s, 99) <= w:
            continue
        visto[s] = w
        for b in (0, 1):
            s2, dw = paso(s, b)
            heapq.heappush(cola, (w + dw, s2))


r["dlibre"] = str(distancia_libre())
r["e5_fer_200"] = pc(1 - (1 - 1e-4) ** bt, 0)
r["e5_fer_30"] = pc(1 - (1 - 1e-4) ** 392, 0)
r["cod_factor"] = es(10 ** ((e_sin - e_con) / 10), 1)

print(json.dumps(r, ensure_ascii=False, indent=1))
