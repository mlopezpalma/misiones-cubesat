"""Ejercicio 6.11: calendario de pasos con un perfil de horizonte.

La elevación mínima depende del azimut: 30° entre 120° y 240° (un
edificio al sur, SUPUESTO) y 10° en el resto. Compara con 10° en todo
el horizonte. Escribe resultados/06_e11_horizonte.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import geometria as G  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib  # noqa: E402
lab = importlib.import_module("06_pasos")

REPO = Path(__file__).resolve().parents[1]
LAT, LON, ALT = 41.389, 2.113, 0.1


def mascara(az):
    """Elevación mínima (°) en función del azimut (°)."""
    return 30.0 if 120.0 <= az <= 240.0 else 10.0


def pasos_con_mascara(elem, jd0, dias, paso_s=10.0):
    """Tramos continuos en que el satélite está sobre la máscara."""
    pasos, dentro, t = [], False, 0.0
    while t <= dias * 86400:
        el, az, _ = G.elevacion(elem, jd0, t, LAT, LON, ALT)
        sobre = el > mascara(az)
        if sobre and not dentro:
            ini, emax = t, el
        if sobre:
            emax = max(emax, el)
        if dentro and not sobre:
            pasos.append({"aos_s": ini, "duracion_s": t - ini,
                          "el_max": emax})
        dentro = sobre
        t += paso_s
    return pasos


def main():
    jd0 = G.jd(2026, 12, 14) - 1 / 24
    elem = lab.orbita_sso(500.0, 10.5, jd0)
    con_m = pasos_con_mascara(elem, jd0, 7)
    ref = G.buscar_pasos(elem, jd0, 7, LAT, LON, ALT, 10.0)
    res = {"mascara": {"n": len(con_m),
                       "min": sum(p["duracion_s"] for p in con_m) / 60},
           "uniforme10": {"n": len(ref),
                          "min": sum(p["duracion_s"] for p in ref) / 60}}
    (REPO / "resultados/06_e11_horizonte.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    print(res)


if __name__ == "__main__":
    main()
