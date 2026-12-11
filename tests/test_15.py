"""Pruebas del capítulo 15: paquetes, planificación y la máquina de
estados de modos (las pruebas automáticas del laboratorio 15)."""
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from ejercicios.generar import generar
from misiones import software_vuelo as SV

REPO = Path(__file__).resolve().parents[1]
BIEN = {"soc": 0.9, "giro": 5.0, "antena_ok": False,
        "sobrecorriente": False, "mag_ok": True}


def tm(**k):
    d = dict(BIEN)
    d.update(k)
    return d


# --- paquetes ---------------------------------------------------------
def test_crc_vector_de_prueba():
    assert SV.crc16_ccitt(b"123456789") == 0x29B1


def test_paquete_ida_y_vuelta_y_corrupcion():
    pkt = SV.paquete(42, 7, b"\x01\x02\x03")
    p = SV.leer_paquete(pkt)
    assert (p["apid"], p["secuencia"], p["datos"], p["tc"]) == \
        (42, 7, b"\x01\x02\x03", True)
    for i in range(len(pkt)):          # todo bit invertido se rechaza
        for b in range(8):
            mal = bytearray(pkt)
            mal[i] ^= 1 << b
            with pytest.raises(ValueError):
                SV.leer_paquete(bytes(mal))


# --- planificación ----------------------------------------------------
def test_cota_liu_layland():
    assert SV.cota_liu_layland(1) == pytest.approx(1.0)
    assert SV.cota_liu_layland(1000) == pytest.approx(math.log(2),
                                                      rel=1e-3)


def test_tiempo_respuesta_ejemplo_clasico():
    tareas = [(1, 4), (2, 6), (3, 13)]
    assert [SV.tiempo_respuesta(tareas, i) for i in range(3)] == \
        [1, 3, 10]
    assert SV.tiempo_respuesta([(3, 4), (3, 6)], 1) == math.inf


# --- máquina de estados ----------------------------------------------
def test_silencio_tras_la_separacion():
    e = SV.Estado()
    for t in range(0, SV.SILENCIO_S, 10):
        assert SV.paso(e, t, tm(soc=0.1, sobrecorriente=True)) == \
            "ARRANQUE"                  # nada lo saca del silencio
    assert SV.paso(e, SV.SILENCIO_S, tm()) == "DESPLIEGUE"


def test_despliegue_reintenta_y_sigue():
    e = SV.Estado(modo="DESPLIEGUE", t_modo=0.0)
    t = 0
    while e.modo == "DESPLIEGUE" and t < 5000:
        SV.paso(e, t, tm(antena_ok=False))
        t += 10
    assert e.modo == "ESTABILIZACION" and e.intentos_despliegue == 3


def test_estabilizacion_y_fallo_de_magnetometro():
    e = SV.Estado(modo="ESTABILIZACION")
    assert SV.paso(e, 10, tm(giro=0.5)) == "NOMINAL"
    e = SV.Estado(modo="ESTABILIZACION")
    assert SV.paso(e, 10, tm(mag_ok=False)) == "SEGURO"


@pytest.mark.parametrize("modo", ["DESPLIEGUE", "ESTABILIZACION",
                                  "NOMINAL", "CARGA_UTIL"])
def test_fdir_desde_cualquier_modo(modo):
    e = SV.Estado(modo=modo)
    assert SV.paso(e, 100, tm(sobrecorriente=True)) == "SEGURO"
    e = SV.Estado(modo=modo)
    assert SV.paso(e, 100, tm(soc=0.2)) == "SEGURO"


def test_histeresis_del_modo_seguro():
    e = SV.Estado(modo="SEGURO")
    assert SV.paso(e, 10, tm(soc=0.5), "SALIR_SEGURO") == "SEGURO"
    assert SV.paso(e, 20, tm(soc=0.65), None) == "SEGURO"
    assert SV.paso(e, 30, tm(soc=0.65), "SALIR_SEGURO") == "NOMINAL"


def test_carga_util_exige_bateria():
    e = SV.Estado(modo="NOMINAL")
    assert SV.paso(e, 10, tm(soc=0.6), "CARGA_UTIL") == "NOMINAL"
    assert SV.paso(e, 20, tm(soc=0.8), "CARGA_UTIL") == "CARGA_UTIL"
    assert SV.paso(e, 30, tm(soc=0.55)) == "NOMINAL"


def test_sin_contacto_reinicia_la_radio():
    e = SV.Estado(modo="NOMINAL")
    SV.paso(e, SV.SIN_CONTACTO_S + 10, tm())
    assert e.reinicios_radio == 1 and e.modo == "NOMINAL"


def test_lab15_y_calculos():
    subprocess.run([sys.executable, "-I",
                    str(REPO / "laboratorios/15_modos.py")],
                   check=True, capture_output=True)
    L = json.loads((REPO / "resultados/15_modos.json").read_text())
    motivos = [ev[3] for ev in L["eventos"]]
    assert "sobrecorriente" in motivos and L["soc_min"] > SV.SOC_SEGURO
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap15.py")],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    assert d["crc_vector"] == "0x29B1"


def test_parametricos_15():
    a = generar("15", "estudiante-a", True)
    assert a == generar("15", "estudiante-a", True)
    assert a != generar("15", "estudiante-b", True)


def test_kit_ia_cap15():
    err = json.loads((REPO / "ia/errores/cap15.json").read_text())
    ids = [e["id"] for e in err["errores"]]
    assert 5 <= len(ids) <= 10 and len(set(ids)) == len(ids)
    cap = next((REPO.parent / "capitulos").glob("15-*.md")).read_text()
    for i in ids:
        assert f"| {i} |" in cap
    filas = (REPO / "ia/tarjetas/cap15.csv").read_text().splitlines()
    assert 10 <= len(filas) <= 20
    assert all(f.count(";") == 1 for f in filas)
