"""Ejercicio 17.11: de la proporción de tramas recibidas a la BER y a
la pérdida de implementación del demodulador del laboratorio.

Si una trama de n bits se recibe con probabilidad Pt = (1 − p)ⁿ, la
BER es p = 1 − Pt^(1/n). La pérdida de implementación es lo que hay
que añadir a la Eb/N₀ teórica para tener esa BER.
Lee resultados/17_decodificar.json; escribe 17_e11_perdida.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import enlace as E  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
L = json.loads((REPO / "resultados/17_decodificar.json").read_text())
n = L["bits_trama"]
filas = []
for q in L["barrido"]:
    pt = q["recibidas"]
    if 0 < pt < 1:                       # solo hay información aquí
        p = 1 - pt ** (1 / n)
        e_teo = E.ebn0_requerida(p, "fsk_nc")
        filas.append({"ebn0_db": q["ebn0_db"], "recibidas": pt,
                      "ber": p, "ebn0_teoria_db": e_teo,
                      "perdida_db": q["ebn0_db"] - e_teo})
(REPO / "resultados/17_e11_perdida.json").write_text(
    json.dumps(filas, indent=1))
for f in filas:
    print(f"{f['ebn0_db']:5.1f} dB: BER {f['ber']:.1e}, "
          f"pérdida {f['perdida_db']:.1f} dB")
