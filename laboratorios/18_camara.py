"""Laboratorio 18: dimensionar la cámara de tu misión.

Uso: python laboratorios/18_camara.py
Parte de un requisito de GSD y de un detector y calcula la focal, la
difracción, la franja, el tiempo de integración sin arrastre, la SNR
para varias reflectancias y los datos por imagen y por día frente a lo
que baja el enlace del capítulo 16. El detector y la óptica son
HIPÓTESIS del libro (cifras redondas), no un producto comercial.
Escribe resultados/18_camara.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misiones import carga_util as C  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

MISION = {"h_km": 500.0, "gsd_m": 5.0,
          "banda_um": (0.45, 0.90),       # pancromática, visible + IRC
          "lam_um": 0.65,                 # para la difracción
          "zenit_sol": 30.0, "tau_atm": 0.8}
DETECTOR = {"n_x": 2048, "n_y": 2048, "pixel_um": 5.0, "qe": 0.5,
            "pozo_e": 15000, "lectura_e": 15.0, "bits": 12}
APERTURAS_MM = [50.0, 70.0, 90.0]         # la de 90 mm cabe en un 3U
TAU_OPT = 0.8
REFLECT = [0.05, 0.15, 0.30, 0.60]        # agua, bosque, suelo, nieve
IMAGENES_DIA = 40
COMPRESION = 2.0                          # sin pérdidas (hipótesis)


def disenar(m, d, aperturas):
    """Focal para la GSD y, para cada apertura, difracción y SNR."""
    f = C.focal_para(m["h_km"], d["pixel_um"], m["gsd_m"])
    t = C.t_integracion_max(m["h_km"], m["gsd_m"], 1.0)
    res = {"focal_mm": f, "t_int_s": t,
           "franja_km": C.franja(m["h_km"], d["n_x"], d["pixel_um"], f),
           "v_suelo": C.v_suelo(m["h_km"]), "opciones": []}
    for a in aperturas:
        fn = f / a
        op = {"d_mm": a, "f_num": fn,
              "airy_m": C.airy_suelo(m["h_km"], m["lam_um"], a),
              "q": C.q_optica(m["lam_um"], fn, d["pixel_um"]),
              "snr": {}, "electrones": {}}
        for rho in REFLECT:
            n = C.electrones(rho, *m["banda_um"], a, d["pixel_um"], f,
                             t, d["qe"], TAU_OPT, m["tau_atm"],
                             m["zenit_sol"])
            op["electrones"][str(rho)] = n
            op["snr"][str(rho)] = float(C.snr(n, d["lectura_e"]))
        # la escena más brillante no debe pasar del 80 % del pozo
        n_max = op["electrones"][str(max(REFLECT))]
        op["t_ajuste_s"] = min(t, t * 0.8 * d["pozo_e"] / n_max)
        k = op["t_ajuste_s"] / t
        op["snr_ajuste"] = {r: float(C.snr(n * k, d["lectura_e"]))
                            for r, n in op["electrones"].items()}
        res["opciones"].append(op)
    return res


def main():
    res = disenar(MISION, DETECTOR, APERTURAS_MM)
    d = DETECTOR
    bits = C.bits_imagen(d["n_x"], d["n_y"], d["bits"], 1, COMPRESION)
    res["mb_imagen"] = bits / 8e6
    res["mb_dia"] = IMAGENES_DIA * bits / 8e6
    enl = json.loads((REPO / "resultados/16_balance.json").read_text())
    s = enl["enlaces"]["s_bajada"]
    res["mb_paso_s"] = s["paso45_mbit"] / 8
    res["mision"], res["detector"] = MISION, DETECTOR
    res["imagenes_dia"], res["compresion"] = IMAGENES_DIA, COMPRESION
    (REPO / "resultados/18_camara.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False))
    print(f"focal {res['focal_mm']:.0f} mm, franja "
          f"{res['franja_km']:.1f} km, t_int {res['t_int_s'] * 1e3:.2f}"
          " ms")
    for op in res["opciones"]:
        print(f"  D = {op['d_mm']:.0f} mm: F/{op['f_num']:.1f}, Airy "
              f"{op['airy_m']:.1f} m, Q = {op['q']:.2f}, SNR(0,3) = "
              f"{op['snr']['0.3']:.0f}; ajustado: t = "
              f"{op['t_ajuste_s'] * 1e3:.2f} ms, SNR(0,05) = "
              f"{op['snr_ajuste']['0.05']:.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
