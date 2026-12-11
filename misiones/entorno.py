"""El entorno espacial en órbita baja: oxígeno atómico, ciclos
térmicos, desgasificación, dosis de radiación y tasas de eventos.

Unidades SI salvo que el nombre diga otra cosa (_mm, _um, _krad...).

Fuentes (investigacion/fuentes-verificadas.md):
- Oxígeno atómico: densidad de NRLMSIS 2.1 (misiones.atmosfera).
  Rendimiento de erosión del Kapton H, 3,0·10⁻²⁴ cm³/átomo, el valor
  de referencia de la NASA (Banks, Miller y de Groh, NASA/TM-2004-
  213223 y trabajos de MISSE; NASA-HDBK-6024).
- Desgasificación: CDS Rev. 14.1, 2.1.7 (TML ≤ 1,0 %, CVCM ≤ 0,1 %),
  medidos según ASTM E595-15 (reaprobada en 2021): 24 h a 125 °C y
  menos de 7·10⁻³ Pa, colector a 25 °C.
- Intervalo de Poisson exacto (Garwood, 1936, Biometrika 28, 437-442).
- Densidad del aluminio: 2,70 g/cm³ (valor nominal de la aleación
  6061; hipótesis del libro para el blindaje).
"""
import math

import numpy as np

from misiones import atmosfera as A
from misiones.orbita import MU, R_T, periodo

Y_KAPTON = 3.0e-24 * 1e-6      # m³/átomo (3,0·10⁻²⁴ cm³/átomo)
TML_MAX, CVCM_MAX = 0.010, 0.001
RHO_AL = 2.70                  # g/cm³
ANIO_S = A.ANIO_S              # s, año juliano


def velocidad_orbital(h_km):
    """v = √(μ/r) en m/s (órbita circular)."""
    return math.sqrt(MU / (R_T + h_km)) * 1e3


def flujo_oxigeno(h_km, escenario="medio"):
    """Flujo de oxígeno atómico sobre una cara que mira hacia delante:
    n·v (átomos/m²/s). La velocidad térmica del O (~1 km/s) es mucho
    menor que la orbital y se ignora."""
    return float(A.oxigeno(h_km, escenario)) * velocidad_orbital(h_km)


def fluencia_anual(h_km, escenario="medio", factor=1.0):
    """Átomos/m² en un año; `factor` es la fracción media de la cara
    expuesta (1 si mira siempre hacia delante, 1/π si gira en el plano,
    1/4 si gira al azar como una placa plana de una cara)."""
    return flujo_oxigeno(h_km, escenario) * ANIO_S * factor


def erosion_um(fluencia_m2, rendimiento=Y_KAPTON):
    """Espesor erosionado (µm) = rendimiento · fluencia."""
    return rendimiento * fluencia_m2 * 1e6


def ciclos_termicos(h_km, anios=1.0):
    """Número de eclipses (ciclos térmicos) en una órbita circular
    baja: una por vuelta mientras haya eclipse."""
    return anios * ANIO_S / periodo(R_T + h_km)


def poisson_garwood(k, t, conf=0.95):
    """Intervalo exacto de una tasa de Poisson: k sucesos en un tiempo
    (o exposición) t. Devuelve (estimación, inferior, superior)."""
    from scipy.stats import chi2
    a = 1 - conf
    lo = chi2.ppf(a / 2, 2 * k) / 2 if k > 0 else 0.0
    hi = chi2.ppf(1 - a / 2, 2 * k + 2) / 2
    return k / t, lo / t, hi / t


def dosis_interp(espesores_mm, dosis, t_mm):
    """Dosis a un espesor cualquiera, interpolando log(dosis) frente al
    espesor (las curvas dosis-espesor son casi exponenciales a
    trozos). Acepta arrays."""
    return np.exp(np.interp(t_mm, espesores_mm, np.log(dosis)))


def espesor_minimo(espesores_mm, dosis_anual, anios, tolerancia,
                   rdm=2.0):
    """Espesor de aluminio (mm) con el que rdm·dosis·años ≤ tolerancia
    (misma unidad de dosis). None si ni el mayor espesor basta."""
    t = np.linspace(min(espesores_mm), max(espesores_mm), 4000)
    d = rdm * anios * dosis_interp(espesores_mm, dosis_anual, t)
    ok = np.nonzero(d <= tolerancia)[0]
    return float(t[ok[0]]) if len(ok) else None


def masa_caja_al(x_mm, y_mm, z_mm, t_mm):
    """Masa (kg) de una caja cerrada de aluminio de paredes t_mm con
    medidas exteriores x, y, z (mm)."""
    ext = x_mm * y_mm * z_mm
    inn = max(0.0, (x_mm - 2 * t_mm) * (y_mm - 2 * t_mm)
              * (z_mm - 2 * t_mm))
    return (ext - inn) * 1e-3 * RHO_AL / 1e3
