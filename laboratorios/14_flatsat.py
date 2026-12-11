"""Laboratorio 14: el FlatSat sobre la mesa.

Analiza una grabación del FlatSat (laboratorios/pico/flatsat.py):
regularidad del muestreo, sesgo y ruido del giróscopo (desviación de
Allan), ruido del magnetómetro y calibración de su desplazamiento
(ajuste a una esfera), y el presupuesto de tiempo del bucle con los
buses I2C y UART.

Uso: python laboratorios/14_flatsat.py [grabacion.csv] [t_quieto_s]
Sin argumentos usa datos/flatsat_sintetico.csv (SINTÉTICO) con 300 s
quieta la placa. Escribe resultados/14_flatsat.json.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import computador as C  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
# Hojas de datos (capítulo 14): densidad de ruido y ruido por eje
NSD_HOJA = 0.015                # °/s/√Hz, ICM-20948
RUIDO_M_HOJA = [0.32, 0.32, 0.41]   # μT, LIS3MDL ±12 gauss


def cargar(ruta):
    with open(ruta, encoding="utf-8") as f:
        filas = [ln for ln in f if not ln.startswith("#")]
    d = list(csv.DictReader(filas))
    return {k: np.array([float(x[k]) for x in d]) for k in d[0]}


def allan(x, fs, tau):
    """Desviación de Allan (sin solapar) para un tiempo de promedio
    tau: medias de bloques de tau segundos y sus diferencias."""
    m = int(round(tau * fs))
    nb = len(x) // m
    medias = x[: nb * m].reshape(nb, m).mean(axis=1)
    return np.sqrt(0.5 * np.mean(np.diff(medias) ** 2))


def esfera(p):
    """Ajuste lineal |p − c|² = R²: p·p = 2c·p + (R² − c·c)."""
    M = np.column_stack([2 * p, np.ones(len(p))])
    sol, *_ = np.linalg.lstsq(M, (p ** 2).sum(axis=1), rcond=None)
    c = sol[:3]
    R = np.sqrt(sol[3] + c @ c)
    resid = np.linalg.norm(p - c, axis=1) - R
    return c, R, float(np.sqrt((resid ** 2).mean()))


def presupuesto(f_i2c, baudios=115200, periodo=0.1):
    """Tiempo de bus por ciclo: 6 bytes del LIS3MDL y 6 del giróscopo
    por I2C, y una línea de unos 60 caracteres por la UART."""
    t_i2c = C.i2c_tiempo(6, f_i2c) * 2
    t_uart = C.uart_tiempo(60, baudios)
    return {"f_i2c": f_i2c, "t_i2c_ms": t_i2c * 1e3,
            "t_uart_ms": t_uart * 1e3,
            "ocupacion": (t_i2c + t_uart) / periodo}


def analizar(d, t_quieto):
    t = d["t_s"]
    dt = np.diff(t)
    fs = 1 / dt.mean()
    q = t < t_quieto
    g = np.column_stack([d["gx"], d["gy"], d["gz"]])
    m = np.column_stack([d["mx"], d["my"], d["mz"]])
    res = {"n": int(len(t)), "fs_hz": float(fs),
           "dt_ms": [float(dt.min() * 1e3), float(dt.max() * 1e3)],
           "sesgo_dps": g[q].mean(axis=0).tolist(),
           "sigma_g_dps": g[q].std(axis=0).tolist(),
           "allan_1s_dps": [float(allan(g[q, j], fs, 1.0))
                            for j in range(3)],
           "allan_10s_dps": [float(allan(g[q, j], fs, 10.0))
                             for j in range(3)],
           "sigma_m_uT": m[q].std(axis=0).tolist()}
    c, R, rms = esfera(m[~q])
    res.update({"offset_uT": c.tolist(), "campo_uT": float(R),
                "resid_esfera_uT": rms,
                "campo_crudo_uT": float(np.linalg.norm(m[q].mean(0)))})
    res["bus"] = [presupuesto(f) for f in (100e3, 400e3, 1e6)]
    return res


def main(argv):
    ruta = Path(argv[0]) if argv else REPO / "datos/flatsat_sintetico.csv"
    t_quieto = float(argv[1]) if len(argv) > 1 else 300.0
    res = analizar(cargar(ruta), t_quieto)
    res["fuente"] = ruta.name
    res["sintetico"] = ruta.name == "flatsat_sintetico.csv"
    res["nsd_hoja"] = NSD_HOJA
    res["ruido_m_hoja"] = RUIDO_M_HOJA
    (REPO / "resultados/14_flatsat.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    print(f"fs = {res['fs_hz']:.2f} Hz; sesgo "
          f"{np.round(res['sesgo_dps'], 3)} °/s; Allan(1 s) "
          f"{np.round(res['allan_1s_dps'], 4)} °/s")
    print(f"desplazamiento {np.round(res['offset_uT'], 1)} μT; "
          f"|B| = {res['campo_uT']:.2f} μT")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
