"""Genera datos/dosis_espesor_sintetica.csv: una curva dosis-espesor
SINTÉTICA para practicar el laboratorio 7.

NO ES UNA SALIDA DE NINGÚN MODELO NI UNA MEDIDA. Tiene la forma típica
de las curvas de SHIELDOSE-2 en órbita baja (una caída rápida por los
electrones atrapados, que el aluminio para en pocos milímetros, y una
cola lenta por los protones), con valores inventados y un 5 % de ruido
(semilla 2026). Para tu informe, genera la curva real de tu órbita en
SPENVIS (AE8/AP8 + SHIELDOSE-2) y pásala al laboratorio.
Columnas: espesor de aluminio (mm) y dosis en silicio (rad/año).
"""
from pathlib import Path

import numpy as np

ESPESORES = [0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0,
             5.0, 6.0, 8.0, 10.0]


def main():
    rng = np.random.default_rng(2026)
    t = np.array(ESPESORES)
    d = 3.0e4 * np.exp(-t / 0.35) + 400.0 * t ** -0.6
    d *= 1 + 0.05 * rng.standard_normal(len(t))
    ruta = Path(__file__).resolve().parent / "dosis_espesor_sintetica.csv"
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("# SINTÉTICO (datos/generar_dosis_sintetica.py, semilla "
                "2026): no es una órbita real\n")
        f.write("espesor_mm,dosis_rad_anio\n")
        for a, b in zip(t, d):
            f.write(f"{a:g},{b:.4g}\n")
    print(ruta.name)


if __name__ == "__main__":
    main()
