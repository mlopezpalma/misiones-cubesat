"""Laboratorio 4: propagar la ISS con datos públicos y compararla con
la efeméride que publica la NASA.

Datos reales (no se guardan en el repositorio; van a ~/.cache/libro020):
- OMM de CelesTrak (CCSDS 502.0-B-3, formato JSON) del objeto 25544.
- OEM de la NASA (JSC/FOD/TOPO), estados cada 4 min en EME2000, UTC.

Tres modelos desde los mismos elementos medios del OMM: Kepler (dos
cuerpos), Kepler con las tasas seculares de J2 y SGP4. Necesita sgp4 y
skyfield (requirements.txt): ~/.venvs/libro020/bin/python.
Escribe resultados/04_propagar_iss.json.
"""
import json
import math
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from misiones import orbita as O  # noqa: E402

CACHE = Path.home() / ".cache" / "libro020"
URL_OMM = ("https://celestrak.org/NORAD/elements/gp.php"
           "?CATNR=25544&FORMAT=JSON")
URL_OEM = ("https://nasa-public-data.s3.amazonaws.com/iss-coords/"
           "current/ISS_OEM/ISS.OEM_J2K_EPH.txt")


def descargar(url, nombre):
    """Descarga una vez a la caché y devuelve la ruta local."""
    CACHE.mkdir(parents=True, exist_ok=True)
    ruta = CACHE / nombre
    if not ruta.exists():
        print("descargando", url)
        urllib.request.urlretrieve(url, ruta)
    return ruta


def fecha(texto):
    """'2026-12-09T21:44:06.443232' -> datetime UTC."""
    return datetime.fromisoformat(texto).replace(tzinfo=timezone.utc)


def leer_oem(ruta):
    """Lista de (fecha, r km, v km/s) de las líneas de datos."""
    filas = []
    for ln in Path(ruta).read_text().splitlines():
        p = ln.split()
        if len(p) == 7 and p[0][:2] == "20" and "T" in p[0]:
            v = [float(x) for x in p[1:]]
            filas.append((fecha(p[0]), np.array(v[:3]),
                          np.array(v[3:])))
    return filas


def elementos_omm(omm):
    """Elementos medios del OMM (TEME) para los propagadores del libro:
    a de la tercera ley con el movimiento medio, ángulos en rad."""
    n = omm["MEAN_MOTION"] * 2 * math.pi / O.DIA_S      # rad/s
    a = (O.MU / n ** 2) ** (1 / 3)
    rad = math.radians
    return (a, omm["ECCENTRICITY"], rad(omm["INCLINATION"]),
            rad(omm["RA_OF_ASC_NODE"]), rad(omm["ARG_OF_PERICENTER"]),
            rad(omm["MEAN_ANOMALY"]))


def modelos(omm):
    """Devuelve una función t -> {modelo: r en GCRS (km)}."""
    from sgp4 import omm as somm
    from sgp4.api import Satrec, jday
    from skyfield.api import load
    from skyfield.sgp4lib import TEME

    sat = Satrec()
    somm.initialize(sat, omm)
    ts = load.timescale(builtin=True)
    t0 = fecha(omm["EPOCH"])
    el = elementos_omm(omm)
    n_omm = omm["MEAN_MOTION"] * 2 * math.pi / O.DIA_S   # con J2

    def en(t):
        dt = (t - t0).total_seconds()
        tt = ts.from_datetime(t)
        giro = TEME.rotation_at(tt).T          # TEME -> GCRS
        jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute,
                      t.second + t.microsecond / 1e6)   # UTC
        err, r_sgp4, _ = sat.sgp4(jd, fr)
        if err:
            raise RuntimeError(f"SGP4: error {err}")
        return {"SGP4": giro @ np.array(r_sgp4),
                "Kepler": giro @ O.propagar_kepler(el, dt)[0],
                "Kepler+J2": giro @ O.propagar_j2(
                    el, dt, n_total=n_omm)[0]}
    return t0, en


def ric(dr, r, v):
    """Componentes radial, a lo largo de la traza y normal de dr."""
    ur = r / np.linalg.norm(r)
    un = np.cross(r, v)
    un /= np.linalg.norm(un)
    ut = np.cross(un, ur)
    return float(dr @ ur), float(dr @ ut), float(dr @ un)


def nodo_oem(filas):
    """Ascensión recta del nodo (°) de cada estado del OEM y su
    deriva media por ajuste lineal (°/día)."""
    t0 = filas[0][0]
    dias, raan = [], []
    for t, r, v in filas:
        dias.append((t - t0).total_seconds() / O.DIA_S)
        raan.append(math.degrees(O.estado_a_elementos(r, v)[3]))
    raan = np.degrees(np.unwrap(np.radians(raan)))
    return float(np.polyfit(dias, raan, 1)[0]), filas[-1][0] - t0


def giro_teme_gcrs(epoca):
    """Ángulo total (°) del giro entre TEME y GCRS en la época."""
    from skyfield.api import load
    from skyfield.sgp4lib import TEME
    ts = load.timescale(builtin=True)
    m = TEME.rotation_at(ts.from_datetime(fecha(epoca)))
    return math.degrees(math.acos((np.trace(m) - 1) / 2))


def main(argv):
    ruta_omm = Path(argv[0]) if argv else descargar(URL_OMM,
                                                    "iss_omm.json")
    ruta_oem = Path(argv[1]) if len(argv) > 1 else descargar(
        URL_OEM, "iss_oem_j2k.txt")
    omm = json.loads(ruta_omm.read_text())[0]
    filas = leer_oem(ruta_oem)
    t0, en = modelos(omm)
    serie = []
    for t, r, v in filas:
        dt = (t - t0).total_seconds() / O.DIA_S
        if dt < -0.4 or dt > 5.0:
            continue
        pos = en(t)
        fila = {"dias": dt}
        for k, rk in pos.items():
            fila[k] = float(np.linalg.norm(rk - r))
        fila["SGP4_ric"] = ric(pos["SGP4"] - r, r, v)
        serie.append(fila)
    deriva, span = nodo_oem(filas)
    el = elementos_omm(omm)
    giro = giro_teme_gcrs(omm["EPOCH"])
    salida = {
        "omm": {k: omm[k] for k in ("OBJECT_NAME", "EPOCH",
                                    "MEAN_MOTION", "ECCENTRICITY",
                                    "INCLINATION", "BSTAR",
                                    "MEAN_MOTION_DOT")},
        "oem_inicio": filas[0][0].isoformat(),
        "oem_fin": filas[-1][0].isoformat(),
        "oem_n": len(filas),
        "a_km": el[0],
        "giro_teme_gcrs_deg": giro,
        "deriva_nodo_oem_deg_dia": deriva,
        "deriva_nodo_j2_deg_dia": O.grados_por_dia(
            O.tasas_j2(el[0], el[1], el[2])[0]),
        "serie": serie,
    }
    out = REPO / "resultados" / "04_propagar_iss.json"
    out.write_text(json.dumps(salida, indent=1, default=str))
    for d in (0.0, 1.0, 3.0, 5.0):
        f = min(serie, key=lambda s: abs(s["dias"] - d))
        print(f"{f['dias']:5.2f} d  SGP4 {f['SGP4']:9.2f} km  "
              f"Kepler {f['Kepler']:9.1f} km  "
              f"J2 {f['Kepler+J2']:8.1f} km")
    print(f"nodo: {deriva:.3f} °/día (OEM), "
          f"{salida['deriva_nodo_j2_deg_dia']:.3f} °/día (J2)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
