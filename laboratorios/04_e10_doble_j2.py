"""Ejercicio 4.10: Kepler + J2 sumando la corrección de J2 al
movimiento medio del OMM (que ya la incluye). Reutiliza el
laboratorio 4 y escribe resultados/04_e10_doble_j2.json."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from misiones import orbita as O  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "lab04", REPO / "laboratorios/04_propagar_iss.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)


def main():
    from skyfield.api import load
    from skyfield.sgp4lib import TEME
    omm = json.loads(L.descargar(L.URL_OMM, "iss_omm.json")
                     .read_text())[0]
    filas = L.leer_oem(L.descargar(L.URL_OEM, "iss_oem_j2k.txt"))
    t0 = L.fecha(omm["EPOCH"])
    el = L.elementos_omm(omm)
    ts = load.timescale(builtin=True)
    salida = {}
    for t, r, v in filas:
        dias = (t - t0).total_seconds() / O.DIA_S
        for d in (1, 3):
            if abs(dias - d) < 0.0015:
                giro = TEME.rotation_at(ts.from_datetime(t)).T
                dt = dias * O.DIA_S
                doble = giro @ O.propagar_j2(el, dt)[0]   # sin n_total
                salida[str(d)] = {
                    "error_km": float(np.linalg.norm(doble - r)),
                    "ric_km": L.ric(doble - r, r, v)}
    a, e, i = el[:3]
    dm, dw = O.tasas_j2(a, e, i)[2], O.tasas_j2(a, e, i)[1]
    salida["dm_sobre_n"] = dm / O.movimiento_medio(a)
    out = REPO / "resultados" / "04_e10_doble_j2.json"
    out.write_text(json.dumps(salida, indent=1))
    print(json.dumps(salida, indent=1))


if __name__ == "__main__":
    main()
