"""Estructura y mecanismos: materiales, frecuencias propias (fórmula,
diferencias finitas y elementos finitos) y el quemador de hilo.

Unidades SI (m, kg, s, Pa, K) salvo que el nombre diga otra cosa.
Solo usa numpy: los problemas de autovalores se resuelven con
numpy.linalg.

Fuentes (investigacion/fuentes-verificadas.md):
- Aluminio 6061-T6: NIST, Cryogenic Technologies Group, «Material
  Properties: 6061-T6 Aluminum (UNS A96061)»
  (trc.nist.gov/cryogenics/materials), ajustes de E(T), k(T), cp(T) y
  dilatación térmica (válidos hasta unos 300 K); se evalúan a 293 K.
  Densidad 2,70 g/cm³, coeficiente de Poisson 0,33 y límite elástico
  de 276 MPa: valores típicos de las hojas de datos de distribuidores
  [S], no de una norma de diseño (para diseñar, usa los admisibles
  del MMPDS o de tu proveedor).
- CDS Rev. 14.1 (Cal Poly, 2022), § 2.2.5–2.2.13: raíles de 8,5 mm
  de ancho como mínimo, rugosidad < 1,6 µm, cantos con radio ≥ 1 mm,
  aluminio 7075, 6061, 6082, 5005 o 5052, anodizado duro.
- AZUR SPACE, hoja de datos 3G30-Advanced (6x12), DB 00010893-02,
  24-mar-2026: masa del conjunto célula-interconector-vidrio
  ≤ 123 mg/cm².
- Viga en voladizo y placa apoyada: soluciones clásicas de
  Euler-Bernoulli y de Kirchhoff (Blevins, *Formulas for Natural
  Frequency and Mode Shape*, 1979): βL = 1,8751; 4,6941; 7,8548…
"""
import math
from dataclasses import dataclass

import numpy as np

T_REF = 293.0      # K: temperatura a la que se evalúan los ajustes NIST


def _poly(c, x):
    return sum(ci * x ** i for i, ci in enumerate(c))


def _log_fit(c, t):
    x = math.log10(t)
    return 10 ** _poly(c, x)


# Coeficientes de los ajustes del NIST para 6061-T6
_NIST_E = [7.771221e1, 1.030646e-2, -2.924100e-4, 8.993600e-7,
           -1.070900e-9]
_NIST_K = [0.07918, 1.0957, -0.07277, 0.08084, 0.02803, -0.09464,
           0.04179, -0.00571, 0.0]
_NIST_CP = [46.6467, -314.292, 866.662, -1298.3, 1162.27, -637.795,
            210.351, -38.3094, 2.96344]
_NIST_L = [-4.1277e2, -3.0389e-1, 8.7696e-3, -9.9821e-6, 0.0]


def al6061_E(t=T_REF):
    """Módulo de Young del 6061-T6 en Pa (ajuste NIST, 2–295 K)."""
    return _poly(_NIST_E, t) * 1e9


def al6061_k(t=T_REF):
    """Conductividad térmica en W/(m·K) (ajuste NIST, 1–300 K)."""
    return _log_fit(_NIST_K, t)


def al6061_cp(t=T_REF):
    """Calor específico en J/(kg·K) (ajuste NIST, 4–300 K)."""
    return _log_fit(_NIST_CP, t)


def al6061_dilatacion(t):
    """Dilatación (L − L₂₉₃)/L₂₉₃, adimensional (ajuste NIST)."""
    return _poly(_NIST_L, t) * 1e-5


def al6061_alfa(t=T_REF, dt=1.0):
    """Coeficiente de dilatación lineal en 1/K (derivada del ajuste)."""
    d = al6061_dilatacion(t + dt) - al6061_dilatacion(t - dt)
    return d / (2 * dt)


@dataclass(frozen=True)
class Material:
    nombre: str
    E: float          # Pa
    rho: float        # kg/m³
    nu: float
    alfa: float       # 1/K
    k: float          # W/(m·K)
    cp: float         # J/(kg·K)
    sy: float         # Pa, límite elástico


AL6061 = Material("Al 6061-T6", al6061_E(), 2700.0, 0.33, al6061_alfa(),
                  al6061_k(), al6061_cp(), 276e6)

# CDS Rev. 14.1
RAIL_ANCHO_MIN_MM = 8.5
RAIL_RUGOSIDAD_MAX_UM = 1.6
RAIL_RADIO_MIN_MM = 1.0
MUELLE_SEP_FMAX_N = 6.7      # § 2.2.14.1, recomendación
MUELLE_SEP_CARRERA_MM = 2.5
ESPERA_DESPLIEGUE_MIN = 30   # § 2.4.4
# AZUR 3G30-Advanced (6x12), conjunto con vidrio: ≤ 123 mg/cm²
MASA_CIC_KG_M2 = 1.23

BETA_L_VOLADIZO = (1.875104068711961, 4.694091132974175,
                   7.854757438237613)


# ---------------------------------------------------------- fórmulas
def rigidez_placa(e, h, nu):
    """Rigidez a flexión D = E·h³/(12(1 − ν²)) en N·m."""
    return e * h ** 3 / (12 * (1 - nu * nu))


def f_placa_apoyada(a, b, h, mat=AL6061, masa_extra=0.0, m=1,
                    n=1):
    """Frecuencia propia (Hz) del modo (m, n) de una placa rectangular
    simplemente apoyada en sus cuatro bordes (Kirchhoff):
    ω = π²·[(m/a)² + (n/b)²]·√(D/μ), con μ = ρ·h + masa extra por
    unidad de área (kg/m²) repartida de modo uniforme."""
    d = rigidez_placa(mat.E, h, mat.nu)
    mu = mat.rho * h + masa_extra
    w = math.pi ** 2 * ((m / a) ** 2 + (n / b) ** 2) * math.sqrt(
        d / mu)
    return w / (2 * math.pi)


def f_voladizo(l, ei, m_lin, modo=1):
    """Frecuencia (Hz) del modo de una viga en voladizo de
    Euler-Bernoulli: ω = (βL)²·√(EI/(m·L⁴))."""
    bl = BETA_L_VOLADIZO[modo - 1]
    return bl ** 2 * math.sqrt(ei / (m_lin * l ** 4)) / (2 * math.pi)


def f_masa_muelle(k, m):
    """Oscilador de un grado de libertad: f = √(k/m)/(2π)."""
    return math.sqrt(k / m) / (2 * math.pi)


def margen_seguridad(admisible, aplicada, fs):
    """MS = admisible/(FS·aplicada) − 1; debe ser ≥ 0."""
    return admisible / (fs * aplicada) - 1


def tension_viga(m_flector, h, b):
    """Tensión máxima de flexión σ = 6M/(b·h²) en una sección
    rectangular de ancho b y canto h."""
    return 6 * m_flector / (b * h * h)


# ------------------------------------------ autovalores con numpy
def autovalores_generalizados(k, m, n=3):
    """Los n menores ω² de K·x = ω²·M·x, con M simétrica definida
    positiva: Cholesky M = L·Lᵀ y autovalores de L⁻¹·K·L⁻ᵀ."""
    lch = np.linalg.cholesky(m)
    li = np.linalg.inv(lch)
    a = li @ k @ li.T
    w2, v = np.linalg.eigh((a + a.T) / 2)
    x = li.T @ v
    return w2[:n], x[:, :n]


def fem_voladizo(l, ei, m_lin, n_elem, k_bisagra=None, m_punta=0.0,
                 n_modos=3, devolver_modos=False):
    """Viga en voladizo con n_elem elementos de Euler-Bernoulli
    (funciones de Hermite cúbicas, masa consistente).

    k_bisagra: rigidez a giro de la raíz en N·m/rad; None = empotrada.
    Devuelve las frecuencias en Hz (y, si se pide, los modos: las
    flechas en los nodos, normalizadas a 1 en la punta)."""
    le = l / n_elem
    a, b = le, le * le
    ke = ei / le ** 3 * np.array([[12, 6 * a, -12, 6 * a],
                                  [6 * a, 4 * b, -6 * a, 2 * b],
                                  [-12, -6 * a, 12, -6 * a],
                                  [6 * a, 2 * b, -6 * a, 4 * b]])
    me = m_lin * le / 420 * np.array(
        [[156, 22 * a, 54, -13 * a],
         [22 * a, 4 * b, 13 * a, -3 * b],
         [54, 13 * a, 156, -22 * a],
         [-13 * a, -3 * b, -22 * a, 4 * b]])
    ndof = 2 * (n_elem + 1)
    kg = np.zeros((ndof, ndof))
    mg = np.zeros((ndof, ndof))
    for e in range(n_elem):
        s = slice(2 * e, 2 * e + 4)
        kg[s, s] += ke
        mg[s, s] += me
    mg[-2, -2] += m_punta
    if k_bisagra is None:
        libres = list(range(2, ndof))    # flecha y giro nulos
    else:
        kg[1, 1] += k_bisagra            # muelle de giro en la raíz
        libres = list(range(1, ndof))    # solo la flecha es nula
    kr = kg[np.ix_(libres, libres)]
    mr = mg[np.ix_(libres, libres)]
    w2, x = autovalores_generalizados(kr, mr, n_modos)
    f = np.sqrt(np.maximum(w2, 0)) / (2 * math.pi)
    if not devolver_modos:
        return f
    completos = np.zeros((ndof, n_modos))
    completos[libres, :] = x
    flechas = completos[0::2, :]
    flechas = flechas / flechas[-1, :]
    return f, flechas


def laplaciano_dirichlet(nx, ny, dx, dy):
    """Laplaciano de cinco puntos en una rejilla interior nx × ny con
    valor nulo en el borde (matriz densa, para rejillas pequeñas)."""
    n = nx * ny
    lap = np.zeros((n, n))
    for j in range(ny):
        for i in range(nx):
            p = j * nx + i
            lap[p, p] = -2 / dx ** 2 - 2 / dy ** 2
            if i > 0:
                lap[p, p - 1] = 1 / dx ** 2
            if i < nx - 1:
                lap[p, p + 1] = 1 / dx ** 2
            if j > 0:
                lap[p, p - nx] = 1 / dy ** 2
            if j < ny - 1:
                lap[p, p + nx] = 1 / dy ** 2
    return lap


def fd_placa_apoyada(a, b, h, mat=AL6061, masa_extra=0.0, nx=20,
                     ny=None):
    """Primera frecuencia (Hz) de la placa apoyada por diferencias
    finitas. En una placa simplemente apoyada, w = 0 y ∇²w = 0 en el
    borde, así que el operador biarmónico es el cuadrado del
    laplaciano con condición de Dirichlet: ω² = (D/μ)·λ², con λ el
    menor autovalor (en valor absoluto) del laplaciano discreto."""
    if ny is None:
        ny = max(3, int(round(nx * b / a)))
    dx, dy = a / (nx + 1), b / (ny + 1)
    lam = np.linalg.eigvalsh(-laplaciano_dirichlet(nx, ny, dx, dy))[0]
    d = rigidez_placa(mat.E, h, mat.nu)
    mu = mat.rho * h + masa_extra
    return lam * math.sqrt(d / mu) / (2 * math.pi)


# ------------------------------------------------ quemador de hilo
def quemador(p_w, c_j_k, g_w_k, dt_k):
    """Resistencia que calienta un hilo de sujeción, como un nodo
    térmico: C·dT/dt = P − G·(T − T₀).

    Devuelve (ΔT final = P/G, constante de tiempo τ = C/G en s,
    tiempo en s para subir dt_k o math.inf si P/G ≤ dt_k).
    t = −τ·ln(1 − G·ΔT/P)."""
    dt_fin = p_w / g_w_k
    tau = c_j_k / g_w_k
    if dt_fin <= dt_k:
        return dt_fin, tau, math.inf
    return dt_fin, tau, -tau * math.log(1 - dt_k / dt_fin)
