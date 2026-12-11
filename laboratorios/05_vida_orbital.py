"""Laboratorio 5: curva de vida orbital de tu CubeSat.

Uso: python laboratorios/05_vida_orbital.py [formato] [masa_kg]
Por defecto, un 3U de 4,0 kg que gira al azar (A = S/4, Cauchy).
Escribe resultados/05_vida_orbital.json con la vida orbital frente a
la altitud con actividad solar baja y alta constantes, y con un ciclo
solar idealizado de 11 años empezando en 11 fases distintas (como
pide la ESA: la mediana sobre un ciclo completo).
"""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import atmosfera as A  # noqa: E402
from misiones import cubesat as C  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
ALTITUDES = list(range(300, 701, 25))      # km
FASES = list(range(11))                    # años desde el mínimo


def satelite(nombre="3U", masa=4.0):
    """B de un formato de la CDS que gira al azar."""
    f = C.FORMATOS[nombre]
    area = f.superficie_m2 / 4                 # teorema de Cauchy
    return {"formato": nombre, "masa_kg": masa, "area_m2": area,
            "B": A.coef_balistico(masa, area)}


def vida_ciclo(h, b, fase):
    """Vida con F10.7 sinusoidal (70–200 sfu) que empieza en `fase`."""
    return A.vida_orbital(h, b, f107=lambda t: A.ciclo_solar(t, fase),
                          dt_dias=2.0)


def curva(b):
    filas = []
    for h in ALTITUDES:
        ciclo = [vida_ciclo(h, b, f) for f in FASES]
        filas.append({
            "h_km": h,
            "bajo": A.vida_orbital(h, b, "bajo", dt_dias=2.0),
            "alto": A.vida_orbital(h, b, "alto", dt_dias=2.0),
            "ciclo_min": min(ciclo), "ciclo_max": max(ciclo),
            "ciclo_mediana": statistics.median(ciclo)})
    return filas


def altitud_limite(filas, clave, plazo):
    """Altitud (km) en la que la vida cruza el plazo (interpolación
    lineal del logaritmo de la vida entre puntos de la curva)."""
    import math
    for f0, f1 in zip(filas, filas[1:]):
        v0, v1 = f0[clave], f1[clave]
        if v0 <= plazo < v1:
            x = (math.log(plazo) - math.log(v0)) / (math.log(v1)
                                                    - math.log(v0))
            return f0["h_km"] + x * (f1["h_km"] - f0["h_km"])
    return None


def main(argv):
    nombre = argv[0] if argv else "3U"
    masa = float(argv[1]) if len(argv) > 1 else 4.0
    sat = satelite(nombre, masa)
    filas = curva(sat["B"])
    lim = {f"{c}_{p}": altitud_limite(filas, c, p)
           for c in ("bajo", "alto", "ciclo_mediana") for p in (5, 25)}
    res = {"satelite": sat, "cd": A.CD, "curva": filas,
           "altitud_limite_km": lim,
           "hipotesis": "órbita circular, C_D = 2,2, A = S/4, "
                        "NRLMSIS 2.1 media global, ciclo de 11 años "
                        "entre 70 y 200 sfu"}
    salida = REPO / "resultados/05_vida_orbital.json"
    salida.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(f"{nombre} de {masa} kg: B = {sat['B']:.1f} kg/m²")
    for f in filas[::4]:
        print(f"  {f['h_km']} km: {f['bajo']:.2f} a {f['alto']:.2f} "
              f"años; mediana del ciclo {f['ciclo_mediana']:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
