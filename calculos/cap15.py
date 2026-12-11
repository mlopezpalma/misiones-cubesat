"""Capítulo 15 — cifras de «Software de vuelo».

El caso Ariane 501 (informe de la comisión, 1996), versiones de los
marcos de software, planificación de tareas, paquetes CCSDS con CRC y
los resultados del laboratorio (resultados/15_modos.json, que escribe
laboratorios/15_modos.py). Imprime un JSON {clave: texto}.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import software_vuelo as SV  # noqa: E402
from misiones.formato import con, es, pc  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

DATOS = {
    # Ariane 501 Inquiry Board report, París, 19 de julio de 1996
    "a501_fecha": "4 de junio de 1996", "a501_informe": "19 de julio de 1996",
    "a501_sri_s": 36.7, "a501_rotura_s": 39.0, "a501_ciclo_ms": 72,
    "a501_alineado_s": 40.0,
    # versiones (investigacion/fuentes-verificadas.md, 2026-12-10)
    "cfs": "7.0.1", "fprime": "4.4.2", "freertos": "V11.3.3",
}

r = {k: (es(v, 1) if isinstance(v, float) else str(v))
     for k, v in DATOS.items()}
r["a501_sri_s"] = con(DATOS["a501_sri_s"], "s", 1)
r["a501_rotura_s"] = con(DATOS["a501_rotura_s"], "s", 0)
r["a501_ciclo_ms"] = con(DATOS["a501_ciclo_ms"], "ms", 0)
r["a501_alineado_s"] = con(DATOS["a501_alineado_s"], "s", 0)
r["int16_max"] = es(2 ** 15 - 1, 0)
r["int16_min"] = es(-2 ** 15, 0)

# --- planificación de tareas (ejemplo 15.2, hipótesis) -------------
TAREAS = [("ADCS", 8, 100), ("vigilancia", 20, 500),
          ("telemetría", 40, 1000), ("carga útil", 300, 5000)]
tc = [(c, t) for _, c, t in TAREAS]
U = SV.utilizacion(tc)
r["rm_U"] = pc(U, 1)
r["rm_cota"] = pc(SV.cota_liu_layland(len(tc)), 1)
r["rm_lim"] = pc(math.log(2), 1)
for i, (n, c, t) in enumerate(TAREAS):
    k = n.split()[0].replace("í", "i")
    r[f"rm_{k}_C"] = con(c, "ms", 0)
    r[f"rm_{k}_T"] = con(t, "ms", 0)
    r[f"rm_{k}_R"] = con(SV.tiempo_respuesta(tc, i), "ms", 0)
# si la carga útil tarda 2 s en lugar de 300 ms
tc2 = tc[:3] + [(2000, 5000)]
r["rm2_U"] = pc(SV.utilizacion(tc2), 1)
r["rm2_R"] = con(SV.tiempo_respuesta(tc2, 3), "ms", 0)
# y si se le da por error la prioridad más alta
tc3 = [(300, 5000)] + tc[:3]
r["rm3_R_adcs"] = con(SV.tiempo_respuesta([(300, 5000), (8, 10 ** 9)], 1),
                      "ms", 0)
r["rm3_cumple"] = ("sí" if SV.tiempo_respuesta(tc3, 1) <= 100
                   else "no")

for n in (1, 2):
    r[f"rm_cota{n}"] = pc(SV.cota_liu_layland(n), 1)
# ejercicio 5 b): telemetría cada 200 ms (pasa a la segunda prioridad)
tc5 = [(8, 100), (40, 200), (20, 500), (300, 5000)]
r["e5_U"] = pc(SV.utilizacion(tc5), 1)
r["e5_R"] = ", ".join(con(SV.tiempo_respuesta(tc5, i), "ms", 0)
                      for i in range(4))

# --- paquetes y CRC -------------------------------------------------
r["crc_vector"] = f"0x{SV.crc16_ccitt(b'123456789'):04X}"
pkt = SV.paquete(42, 7, b"\x01\x02\x03")
r["pkt_hex"] = " ".join(f"{b:02X}" for b in pkt)
r["pkt_len"] = str(len(pkt))
p = SV.leer_paquete(pkt)
r["pkt_apid"] = str(p["apid"])
mal = bytearray(pkt)
mal[7] ^= 0x01
try:
    SV.leer_paquete(bytes(mal))
    r["pkt_mal"] = "aceptado"
except ValueError as e:
    r["pkt_mal"] = f"rechazado ({e})"
r["e6_lon"] = str(100 + 2 - 1)
r["e6_cont"] = es(2 ** 14, 0)
r["p_no_detecta"] = es(2 ** -16 * 1e6, 1) + " por millón"

# --- máquina de estados: hipótesis -----------------------------------
r["silencio"] = con(SV.SILENCIO_S / 60, "min", 0)
r["soc_seguro"] = pc(SV.SOC_SEGURO, 0)
r["soc_salida"] = pc(SV.SOC_SALIDA, 0)
r["soc_carga"] = pc(SV.SOC_CARGA, 0)
r["giro_ok"] = f"{es(SV.GIRO_OK, 0)}°/s"
r["sin_contacto"] = con(SV.SIN_CONTACTO_S / 3600, "h", 0)
for m, w in SV.CONSUMO_W.items():
    r[f"w_{m.lower()}"] = con(w, "W", 1)

# --- laboratorio ---------------------------------------------------
L = json.loads((REPO / "resultados/15_modos.json").read_text())
r["lab_bat"] = con(L["bat_wh"], "Wh", 0)
r["lab_soc0"] = pc(L["soc0"], 0)
r["lab_pluz"] = con(L["p_luz_w"], "W", 1)
r["lab_porb"] = con(L["p_luz_w"] * (1 - L["f_eclipse"]), "W", 1)
r["lab_fecl"] = pc(L["f_eclipse"], 1)
r["lab_socmin"] = pc(L["soc_min"], 0)
r["lab_n_eventos"] = str(len(L["eventos"]))
NOMBRE = {"ARRANQUE": "arranque", "DESPLIEGUE": "despliegue",
          "ESTABILIZACION": "estabilización", "NOMINAL": "nominal",
          "CARGA_UTIL": "carga útil", "SEGURO": "seguro"}
for i, (t, de, a, motivo) in enumerate(L["eventos"]):
    r[f"lab_ev{i}_t"] = con(t / 3600, "h", 2)
    r[f"lab_ev{i}"] = f"{NOMBRE[de]} → {NOMBRE[a]} ({motivo})"
for m, h in L["horas_por_modo"].items():
    r[f"lab_h_{m.lower()}"] = con(h, "h", 1)
bal = L["p_luz_w"] * (1 - L["f_eclipse"]) - SV.CONSUMO_W["CARGA_UTIL"]
r["lab_bal_carga"] = con(bal, "W", 1)
bal_s = L["p_luz_w"] * (1 - L["f_eclipse"]) - SV.CONSUMO_W["SEGURO"]
r["e7_bal"] = con(bal_s, "W", 1)
r["e7_h"] = con(L["bat_wh"] * (SV.SOC_SALIDA - SV.SOC_SEGURO) / bal_s,
                "h", 1)
S = L["serie"]


def soc_en(h):
    i = min(range(len(S["t_h"])), key=lambda k: abs(S["t_h"][k] - h))
    return S["soc"][i]


t_ini, t_fin = L["eventos"][3][0] / 3600, L["eventos"][4][0] / 3600
r["lab_soc_ini_carga"] = pc(soc_en(t_ini), 0)
r["lab_soc_fin_carga"] = pc(soc_en(t_fin), 0)
r["lab_dur_carga"] = con(t_fin - t_ini, "h", 1)
r["lab_soc_seguro"] = pc(soc_en(L["eventos"][5][0] / 3600), 0)

print(json.dumps(r, ensure_ascii=False, indent=1))
