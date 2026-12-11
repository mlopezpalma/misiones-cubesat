"""Pruebas del capítulo 17: CRC, AX.25, AFSK, CCSDS, Viterbi y
autenticación."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

from ejercicios.generar import generar
from misiones import protocolos as P

REPO = Path(__file__).resolve().parents[1]


def test_crc_valores_de_comprobacion():
    # valores estándar del catálogo de CRC con «123456789»
    assert P.crc16_x25(b"123456789") == 0x906E
    assert P.crc16_ccitt(b"123456789") == 0x29B1


def test_trama_ida_y_vuelta():
    t = P.trama_ui(("CQ", 0), ("LIBRO", 1), b"datos")
    d = P.leer_trama(t)
    assert d["origen"] == ("LIBRO", 1) and d["info"] == b"datos"
    mala = bytearray(t)
    mala[20] ^= 0x01
    assert P.leer_trama(bytes(mala)) is None


def test_relleno_nunca_imita_la_bandera():
    rng = np.random.default_rng(3)
    for _ in range(50):
        bits = rng.integers(0, 2, 300).tolist()
        r = P.rellenar(bits)
        s = "".join(map(str, r))
        assert "111111" not in s
        assert P.quitar_relleno(r) == bits


def test_nrzi_ida_y_vuelta():
    bits = [1, 0, 0, 1, 1, 0, 1]
    assert P.de_nrzi(P.nrzi(bits)) == bits


def test_afsk_sin_ruido_y_con_ruido():
    t = P.trama_ui(("CQ", 0), ("LIBRO", 1), bytes(range(30)))
    x = P.afsk(P.nrzi(P.hdlc([t] * 3)))
    assert len(P.demodular(x)) == 3
    rng = np.random.default_rng(1)
    assert len(P.demodular(x + rng.normal(size=len(x)) * 3.0)) == 0


def test_paquete_ccsds():
    p = P.paquete_ccsds(0x1A, 5, b"\x01\x02\x03")
    assert p[:6].hex() == "001ac0050002"
    d = P.leer_paquete(p)
    assert d["apid"] == 0x1A and d["contador"] == 5
    assert d["datos"] == b"\x01\x02\x03"


def test_viterbi_corrige():
    rng = np.random.default_rng(7)
    bits = rng.integers(0, 2, 300).tolist()
    c = P.codificar_conv(bits)
    assert len(c) == 2 * (300 + 6)
    for i in (10, 70, 150, 300, 500):      # errores aislados
        c[i] ^= 1
    assert P.viterbi(c) == bits


def test_autenticacion():
    k = b"clave"
    tc = P.tc_firmar(k, 10, b"ORDEN")
    assert P.tc_verificar(k, tc, 9)[0]
    assert P.tc_verificar(k, tc, 10)[1] == "repetido"
    assert P.tc_verificar(b"otra", tc, 9)[1] == "MAC incorrecta"
    mod = bytearray(tc)
    mod[5] ^= 1
    assert not P.tc_verificar(k, bytes(mod), 9)[0]


def test_laboratorio_sintetico():
    subprocess.run([sys.executable, "-I",
                    str(REPO / "datos/generar_grabacion_afsk.py")],
                   check=True, capture_output=True)
    subprocess.run([sys.executable, "-I",
                    str(REPO / "laboratorios/17_decodificar.py")],
                   check=True, capture_output=True)
    L = json.loads((REPO / "resultados/17_decodificar.json").read_text())
    assert L["tramas_validas"] == 7
    assert [t["contador"] for t in L["telemetria"]] == [0, 1, 2, 3, 4,
                                                         6, 7]
    r = subprocess.run([sys.executable, "-I",
                        str(REPO / "calculos/cap17.py")],
                       capture_output=True, text=True, check=True)
    assert json.loads(r.stdout)["crc_x25"] == "0x906E"


def test_parametricos():
    a = generar("17", "estudiante-a", True)
    assert a == generar("17", "estudiante-a", True)
    assert a != generar("17", "estudiante-b", True)
