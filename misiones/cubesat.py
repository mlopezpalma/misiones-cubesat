"""Formatos CubeSat y PocketQube y la física de un vistazo.

Fuentes (verificadas el 2026-12-10, investigacion/fuentes-verificadas.md):
- CubeSat Design Specification Rev. 14.1, Cal Poly, febrero de 2022:
  tabla 1 (masa máxima típica) y planos del apéndice B (envolvente).
- The PocketQube Standard, Issue 1, 7 de junio de 2018 (TU Delft,
  Alba Orbital y GAUSS): 1P de 50 mm de lado y 250 g como máximo.
- Kopp y Lean (2011), GRL 38, L01706: irradiancia solar total
  1360,8 ± 0,5 W/m² en el mínimo solar de 2008.
- AZUR SPACE, hoja de datos 3G30-Advanced (4x8), 2025: célula de
  30,18 cm², 29,5 % de eficiencia (inicio de vida, AM0 a 1367 W/m²,
  28 °C), Vmp = 2411 mV e Imp = 504 mA.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Formato:
    nombre: str
    x_mm: float          # envolvente sin salientes
    y_mm: float
    z_mm: float
    masa_max_kg: float   # «masa máxima típica»: se puede negociar

    @property
    def volumen_l(self):
        return self.x_mm * self.y_mm * self.z_mm / 1e6

    @property
    def densidad_max(self):
        """Densidad media a masa máxima, en kg/L (= g/cm³)."""
        return self.masa_max_kg / self.volumen_l

    def caras_m2(self):
        """Áreas de las tres caras distintas (xy, xz, yz) en m²."""
        x, y, z = self.x_mm / 1e3, self.y_mm / 1e3, self.z_mm / 1e3
        return x * y, x * z, y * z

    @property
    def superficie_m2(self):
        return 2 * sum(self.caras_m2())

    @property
    def cara_mayor_m2(self):
        return max(self.caras_m2())


FORMATOS = {f.nombre: f for f in [
    Formato("1U", 100.0, 100.0, 113.5, 2.00),
    Formato("1.5U", 100.0, 100.0, 170.2, 3.00),
    Formato("2U", 100.0, 100.0, 227.0, 4.00),
    Formato("3U", 100.0, 100.0, 340.5, 6.00),
    Formato("6U", 226.3, 100.0, 366.0, 12.00),
    Formato("12U", 226.3, 226.3, 366.0, 24.00),
]}
POCKETQUBE_1P = Formato("1P", 50.0, 50.0, 50.0, 0.250)
MASA_1U_REV13 = 1.33     # kg: máximo de 1U en la Rev. 13 (2015)

S_SOL = 1360.8           # W/m², Kopp y Lean (2011)
CELULA_AREA_M2 = 30.18e-4
CELULA_ETA = 0.295       # a 1367 W/m² en la hoja de datos
CELULA_VMP, CELULA_IMP = 2.411, 0.504   # V, A a 1367 W/m²
S_HOJA = 1367.0          # W/m², espectro de referencia de la hoja


def potencia_celula(s=S_SOL, eta=CELULA_ETA, theta_deg=0.0):
    """Potencia de una célula en W a irradiancia s y ángulo theta."""
    import math
    return s * eta * CELULA_AREA_M2 * max(0.0, math.cos(
        math.radians(theta_deg)))


def celulas_en_cara(a_mm, b_mm, cel=(40.0, 80.0), margen_mm=5.0):
    """Células 4 × 8 cm que caben en una cara rectangular, con un
    margen en el borde para raíles y fijaciones (rejilla simple,
    probando las dos orientaciones)."""
    a, b = a_mm - 2 * margen_mm, b_mm - 2 * margen_mm
    c1, c2 = cel
    return max(int(a // c1) * int(b // c2), int(a // c2) * int(b // c1))


from misiones.orbita import R_T  # noqa: E402  km, radio ecuatorial WGS 84


def caida_eclipse(h_km):
    """Fracción de una órbita circular en sombra con β = 0 (sombra
    cilíndrica de radio R_T): arcsen(R_T/r)/π."""
    import math
    return math.asin(R_T / (R_T + h_km)) / math.pi


def potencia_volteo(f, cel_w):
    """Células en las seis caras y potencia media en luz de un
    satélite que gira al azar: cada cara plana recibe de media A/4 de
    su área proyectada (Cauchy), así que P = n·P_célula/4."""
    a, b, c = f.x_mm, f.y_mm, f.z_mm
    n = 2 * (celulas_en_cara(a, b) + celulas_en_cara(a, c)
             + celulas_en_cara(b, c))
    return n, n * cel_w / 4
