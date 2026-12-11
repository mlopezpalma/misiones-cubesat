"""Anexos — cifras del Anexo A (constantes, formatos y unidades) y de la
introducción del libro.

No es el script de un capítulo: lo usan los archivos de anexos/tomo1/
con marcas {=cap_anexos.clave}. Cada cifra sale de la biblioteca
misiones (que da la fuente de cada constante en su docstring) o de una
definición exacta del SI; aquí solo se formatea. Imprime un JSON
{clave: texto}, como los calculos/capNN.py.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from misiones import actitud as AC  # noqa: E402
from misiones import ait as AI  # noqa: E402
from misiones import atmosfera as AT  # noqa: E402
from misiones import cubesat as C  # noqa: E402
from misiones import enlace as EN  # noqa: E402
from misiones import orbita as O  # noqa: E402
from misiones import propulsion as PR  # noqa: E402
from misiones import termico as TE  # noqa: E402
from misiones.estadistica import Z95  # noqa: E402
from misiones.formato import es  # noqa: E402


def cien(x: float, dec: int) -> str:
    """Notación científica del libro: 5,670374419·10⁻⁸."""
    e = math.floor(math.log10(abs(x)))
    sup = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    return f"{es(x / 10 ** e, dec)}·10{str(e).translate(sup)}"


r = {}
# Tierra (WGS 84 y EGM2008, misiones/orbita.py)
r["mu"] = f"{es(O.MU, 4)} km³/s²"
r["r_t"] = f"{es(O.R_T, 3)} km"
r["inv_f"] = es(1 / O.F_T, 9)
r["omega_t"] = f"{cien(O.OMEGA_T, 6)} rad/s"
r["c20"] = cien(O.C20_EGM2008, 14)
r["j2"] = cien(O.J2, 5)
r["omega_sol"] = f"{es(math.degrees(O.OMEGA_SOL) * O.DIA_S, 4)}°/día"
r["anio_tropico"] = f"{es(O.ANIO_TROPICO_DIAS, 7)} días"
# Sol y radiación (misiones/cubesat.py y termico.py)
r["s_sol"] = f"{es(C.S_SOL, 1)} W/m²"
r["s_hoja"] = f"{es(C.S_HOJA, 0)} W/m²"
r["sigma"] = f"{cien(TE.SIGMA, 9)} W/(m²·K⁴)"
# Campo magnético (dipolo del IGRF-14, misiones/actitud.py)
r["igrf_a"] = f"{es(AC.A_IGRF, 1)} km"
r["igrf_b0"] = f"{es(AC.B0_T * 1e6, 2)} µT"
# Constantes físicas (SI 2019 y CODATA, misiones/enlace.py, ait.py,
# propulsion.py)
r["c"] = f"{es(EN.C_LUZ, 0)} m/s"
r["k_b"] = f"{cien(EN.K_B, 6)} J/K"
r["k_b_db"] = f"{es(EN.K_B_DB, 1)} dBW/(K·Hz)"
r["t0"] = f"{es(EN.T0, 0)} K"
r["g0"] = f"{es(AI.G0, 5)} m/s²"
r["r_gas"] = f"{es(PR.R_GAS, 9)} J/(mol·K)"
# Hipótesis y estadística
r["cd"] = es(AT.CD, 1)
r["z95"] = es(Z95, 3)
# Formatos de la CDS Rev. 14.1 y PocketQube (misiones/cubesat.py)
for nombre, f in list(C.FORMATOS.items()) + [("1P", C.POCKETQUBE_1P)]:
    k = nombre.replace(".", "_")
    r[f"fmt_{k}_dim"] = (f"{es(f.x_mm, 1)} × {es(f.y_mm, 1)} × "
                         f"{es(f.z_mm, 1)} mm")
    dec = 3 if f.masa_max_kg < 1 else 2
    r[f"fmt_{k}_masa"] = f"{es(f.masa_max_kg, dec)} kg"
r["masa_1u_rev13"] = f"{es(C.MASA_1U_REV13, 2)} kg"
# GEVS: valor eficaz de los perfiles (misiones/ait.py)
for k, v in AI.GEVS_GRMS.items():
    r[f"gevs_{k}"] = f"{es(v, 1)} grms"
# Conversiones que exigen una cuenta
r["grado_h_rad_s"] = cien(math.radians(1) / 3600, 3)
r["rpm_rad_s"] = es(2 * math.pi / 60, 5)

print(json.dumps(r, ensure_ascii=False, indent=1))
