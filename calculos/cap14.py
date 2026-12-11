"""Capítulo 14 — cifras de «Computador de a bordo».

Hojas de producto citadas (DATOS), código SECDED, efectos de evento
único con depuración de memoria, redundancia triple, tiempos de bus y
resultados del laboratorio (resultados/14_flatsat.json, que escribe
laboratorios/14_flatsat.py). Imprime un JSON {clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import computador as C  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

DATOS = {
    # Raspberry Pi, RP2350 product brief (consultado 2026-12-10)
    "rp2350_mhz": 150, "rp2350_sram_kb": 520,
    # ST, STM32L476RG (página de producto y DS10198)
    "l476_mhz": 80, "l476_flash_kb": 1024, "l476_sram_kb": 128,
    # Frontgrade Gaisler, GR712RC (página de producto)
    "gr712_mhz": 100, "gr712_tid_krad": 300, "gr712_ram_kb": 192,
    # Precios del 2026-12-10 (investigacion/fuentes-verificadas.md)
    "pico2_eur": 5.50, "nucleo_eur": 12.60,
    "lis3mdl_usd": 12.50, "icm20948_usd": 19.95,
    # Hipótesis del capítulo (no son medidas)
    "seu_bit_dia": [1e-7, 1e-6],
}


def sci(x, dec=1, unidad=""):
    e = int(math.floor(math.log10(abs(x))))
    if 0 <= e <= 2:
        return f"{es(x, dec)} {unidad}".strip()
    m = x / 10 ** e
    if round(m, dec) >= 10:
        m, e = m / 10, e + 1
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{es(m, dec)}·10{sup} {unidad}".strip()


r = {}
for k in ("rp2350_mhz", "l476_mhz", "gr712_mhz"):
    r[k] = con(DATOS[k], "MHz", 0)
for k in ("rp2350_sram_kb", "l476_sram_kb", "gr712_ram_kb"):
    r[k] = con(DATOS[k], "KB", 0)
r["l476_flash"] = con(DATOS["l476_flash_kb"] / 1024, "MB", 0)
r["gr712_tid"] = con(DATOS["gr712_tid_krad"], "krad(Si)", 0)
r["pico2_eur"] = con(DATOS["pico2_eur"], "€", 2)
r["nucleo_eur"] = con(DATOS["nucleo_eur"], "€", 2)
r["lis3mdl_usd"] = con(DATOS["lis3mdl_usd"], "USD", 2)
r["icm20948_usd"] = con(DATOS["icm20948_usd"], "USD", 2)
r["sensores_usd"] = con(DATOS["lis3mdl_usd"] + DATOS["icm20948_usd"],
                        "USD", 2)

# --- SECDED --------------------------------------------------------
for k in (8, 16, 32, 64):
    rr = C.n_paridad(k)
    r[f"sec_{k}"] = f"({k + rr + 1}, {k})"
    r[f"sec_{k}_extra"] = pc((rr + 1) / k, 1)
# ejemplo: un byte 0b10110010 con un error y con dos
datos = [1, 0, 1, 1, 0, 0, 1, 0]
cw = C.secded_codificar(datos)
r["ej_cw"] = "".join(map(str, cw))
uno = list(cw)
uno[4] ^= 1
d1, e1 = C.secded_decodificar(uno)
dos = list(cw)
dos[4] ^= 1
dos[9] ^= 1
d2, e2 = C.secded_decodificar(dos)
r["ej_uno"] = e1
r["ej_dos"] = e2
r["ej_uno_ok"] = "sí" if d1 == datos else "no"

# --- SEU y depuración ----------------------------------------------
N_PAL = DATOS["rp2350_sram_kb"] * 1024 * 8 // 32
r["n_pal"] = es(N_PAL, 0)
for i, lam in enumerate(DATOS["seu_bit_dia"]):
    s = f"l{i}"
    r[f"{s}_lam"] = sci(lam, 0, "por bit y día")
    r[f"{s}_dia"] = es(N_PAL * 39 * lam, 2)
    r[f"{s}_anio_sin"] = es(C.errores_no_corregibles_anio(
        N_PAL, 39, lam, 365.25), 2)
    for et, td in (("1h", 1 / 24), ("1d", 1.0), ("30d", 30.0)):
        r[f"{s}_anio_{et}"] = sci(C.errores_no_corregibles_anio(
            N_PAL, 39, lam, td), 1)
mc = C.montecarlo_dobles(N_PAL, 39, 1e-6, 30.0, 3650)
teo = C.errores_no_corregibles_anio(N_PAL, 39, 1e-6, 30.0) * 10
r["mc_10a"] = es(mc, 0)
r["teo_10a"] = es(teo, 1)

# --- TMR -------------------------------------------------------------
for rr in (0.99, 0.9, 0.5, 0.3):
    r[f"tmr_{int(rr * 100)}"] = es(C.fiab_tmr(rr), 4)
r["tmr_cruce"] = es(math.log(2), 2)

# --- buses -----------------------------------------------------------
r["i2c_bits6"] = str(C.i2c_bits_lectura(6))
r["i2c_bits12"] = str(C.i2c_bits_lectura(12))
for f, et in ((100e3, "100k"), (400e3, "400k"), (1e6, "1M")):
    r[f"i2c12_{et}"] = con(C.i2c_tiempo(12, f) * 1e6, "μs", 0)
r["spi12_10M"] = con(C.spi_tiempo(12, 10e6) * 1e6, "μs", 1)
r["uart12"] = con(C.uart_tiempo(12, 115200) * 1e6, "μs", 0)
r["uart60"] = con(C.uart_tiempo(60, 115200) * 1e3, "ms", 2)
r["can_bits8"] = str(C.can_bits_max(8))
r["can_bits0"] = str(C.can_bits_max(0))
r["can_bits8_ext"] = str(C.can_bits_max(8, True))
r["can8_500k"] = con(C.can_tiempo(8, 500e3) * 1e6, "μs", 0)
r["can8_1M"] = con(C.can_tiempo(8, 1e6) * 1e6, "μs", 0)
r["can_ef"] = pc(64 / C.can_bits_max(8), 0)
r["can_12"] = con(2 * C.can_tiempo(6, 500e3) * 1e6, "μs", 0)

# --- ejemplo 14.3: subida de la línea I2C (RC, del 30 % al 70 %) ---
Rp, Cb = 4.7e3, 100e-12
r["rc_R"] = con(Rp / 1e3, "kΩ", 1)
r["rc_C"] = con(Cb * 1e12, "pF", 0)
r["rc_tau"] = con(Rp * Cb * 1e9, "ns", 0)
r["rc_ln"] = es(math.log(0.7 / 0.3), 4)
r["rc_tr"] = con(math.log(0.7 / 0.3) * Rp * Cb * 1e9, "ns", 0)
r["rc_semi"] = con(0.5 / 400e3 * 1e9, "ns", 0)
r["rc_frac"] = pc(math.log(0.7 / 0.3) * Rp * Cb / (0.5 / 400e3), 0)
r["rc_tr_1k"] = con(math.log(0.7 / 0.3) * 1e3 * Cb * 1e9, "ns", 0)
r["rc_i_1k"] = con(3.3 / 1e3 * 1e3, "mA", 1)
r["rc_i_47k"] = con(3.3 / Rp * 1e3, "mA", 2)
# --- ejemplo 14.4: carga de un bus CAN ---------------------------
n_msg, f_msg, br = 10, 10.0, 500e3
r["canl_n"] = str(n_msg)
r["canl_f"] = con(f_msg, "Hz", 0)
r["canl_carga"] = pc(n_msg * f_msg * C.can_bits_max(8) / br, 1)
r["canl_bps"] = es(n_msg * f_msg * C.can_bits_max(8), 0) + " bit/s"

# --- laboratorio (datos SINTÉTICOS salvo que se use una grabación) ---
L = json.loads((REPO / "resultados/14_flatsat.json").read_text())


def v3(v, dec):
    return "(" + "; ".join(es(x, dec) for x in v) + ")"


r["lab_n"] = es(L["n"], 0)
r["lab_fs"] = con(L["fs_hz"], "Hz", 2)
r["lab_dtmin"] = con(L["dt_ms"][0], "ms", 0)
r["lab_dtmax"] = con(L["dt_ms"][1], "ms", 0)
r["lab_sesgo"] = v3(L["sesgo_dps"], 2) + " °/s"
r["lab_sigma_g"] = v3(L["sigma_g_dps"], 3) + " °/s"
r["lab_allan1"] = v3(L["allan_1s_dps"], 4) + " °/s"
r["lab_allan10"] = v3(L["allan_10s_dps"], 4) + " °/s"
r["lab_nsd"] = es(L["nsd_hoja"], 3) + " °/s/√Hz"
r["lab_nsd10"] = es(L["nsd_hoja"] / math.sqrt(10), 4) + " °/s"
r["lab_sigma_m"] = v3(L["sigma_m_uT"], 2) + " μT"
r["lab_offset"] = v3(L["offset_uT"], 1) + " μT"
r["lab_campo"] = con(L["campo_uT"], "μT", 1)
r["lab_crudo"] = con(L["campo_crudo_uT"], "μT", 1)
r["lab_resid"] = con(L["resid_esfera_uT"], "μT", 2)
for b in L["bus"]:
    et = {100e3: "100k", 400e3: "400k", 1e6: "1M"}[b["f_i2c"]]
    r[f"lab_i2c_{et}"] = con(b["t_i2c_ms"], "ms", 2)
    r[f"lab_ocup_{et}"] = pc(b["ocupacion"], 1)
r["lab_uart"] = con(L["bus"][0]["t_uart_ms"], "ms", 2)

print(json.dumps(r, ensure_ascii=False, indent=1))
