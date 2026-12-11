"""Energía (EPS): célula solar de triple unión con modelo de un diodo,
temperatura y degradación; MPPT frente a conexión directa; batería de
ion-litio; y el balance de energía órbita a órbita.

Unidades: V, A, W, Wh, s y °C salvo que el nombre diga otra cosa.
Usa misiones/orbita.py y misiones/geometria.py sin cambiarlos.

Fuentes (investigacion/fuentes-verificadas.md):
- AZUR SPACE, hoja de datos 3G30-Advanced (6x12), DB 00010893-02,
  24 de marzo de 2026: célula de 71,25 cm²; valores típicos del
  conjunto con vidrio (CIC) a AM0, 1367 W/m² y 28 °C, al principio de
  la vida (BOL) y tras fluencias de electrones de 1 MeV; coeficientes
  de temperatura medidos entre 28 y 140 °C; absortividad ≤ 0,91.
- LG Chem, *Product Specification INR18650 MJ1 3500mAh*,
  LRB-PS-CY3500_MJ1, Rev. 1, 30 de junio de 2016: 3350 mAh mínimo,
  3,635 V de media, 4,20 V de carga y 2,50 V de corte, 49,0 g como
  máximo, carga entre 0 y 45 °C y descarga entre −20 y 60 °C; ≥ 80 %
  de la capacidad mínima tras 400 ciclos completos.
- Sombra cilíndrica y ángulo beta: misiones/geometria.py.
"""
import math
from dataclasses import dataclass, field

import numpy as np

from misiones.geometria import fraccion_eclipse
from misiones.orbita import R_T, periodo

from misiones.cubesat import S_HOJA  # noqa: E402  W/m², la de la hoja
T_HOJA = 28.0            # °C
AREA_CELULA_M2 = 71.25e-4

# Conjunto con vidrio (CIC), valores típicos: fluencia (e/cm², 1 MeV)
# → (Voc mV, Isc mA, Vmp mV, Imp mA, η % a 1367 W/m²)
CIC_6X12 = {
    0.0: (2700, 1200, 2400, 1170, 28.8),
    5e13: (2633, 1195, 2326, 1163, 27.8),
    2.5e14: (2584, 1193, 2287, 1161, 27.3),
    5e14: (2552, 1190, 2251, 1157, 26.7),
    1e15: (2519, 1156, 2220, 1124, 25.6),
    1e16: (2341, 918, 2117, 835, 18.2),
}
# Coeficientes de temperatura (célula o CIC): fluencia →
# (dVoc mV/°C, dIsc mA/°C, dVmp mV/°C, dImp mA/°C), de 28 a 140 °C
COEF_T = {
    0.0: (-6.2, 0.85, -6.7, 0.57),
    2.5e14: (-6.5, 0.78, -6.8, 0.47),
    5e14: (-6.6, 0.83, -7.1, 0.57),
    1e15: (-6.7, 0.90, -7.2, 0.66),
}
ALFA_CIC = 0.91      # absortividad solar máxima, vidrio de 100 µm


@dataclass(frozen=True)
class PuntoCelula:
    voc: float
    isc: float
    vmp: float
    imp: float

    @property
    def pmp(self):
        return self.vmp * self.imp

    @property
    def ff(self):
        """Factor de forma Pmp/(Voc·Isc)."""
        return self.pmp / (self.voc * self.isc)


def celula(t_c=T_HOJA, fluencia=0.0):
    """Punto de la célula 6x12 (CIC) a 1367 W/m² y temperatura t_c,
    con la corrección lineal de la hoja de datos. Fuera de 28–140 °C
    la corrección es una extrapolación (hipótesis del libro)."""
    voc, isc, vmp, imp, _ = CIC_6X12[fluencia]
    cf = COEF_T[min(COEF_T, key=lambda f: abs(f - fluencia))]
    d = t_c - T_HOJA
    return PuntoCelula((voc + cf[0] * d) / 1e3, (isc + cf[1] * d) / 1e3,
                       (vmp + cf[2] * d) / 1e3, (imp + cf[3] * d) / 1e3)


# -------------------------------------------------- modelo de un diodo
def _biseccion(f, a, b, n=100):
    fa = f(a)
    for _ in range(n):
        c = 0.5 * (a + b)
        fc = f(c)
        if (fc > 0) == (fa > 0):
            a, fa = c, fc
        else:
            b = c
    return 0.5 * (a + b)


@dataclass(frozen=True)
class Diodo:
    """I = Iph − I0·(exp((V + I·Rs)/a) − 1), sin resistencia en
    paralelo; a = n·k·T/q por unión, sumado en las tres uniones."""
    iph: float
    i0: float
    a: float
    rs: float

    def corriente(self, v, g=1.0):
        """Corriente (A) a tensión v (escalar o vector) e irradiancia
        relativa g = S/1367 W/m² (Iph ∝ g). Bisección vectorizada."""
        v = np.atleast_1d(np.asarray(v, float))
        lo = np.full_like(v, -0.5)
        hi = np.full_like(v, self.iph * g + 1e-9)

        def res(i):
            return (self.iph * g - self.i0 * np.expm1((v + i * self.rs)
                                                       / self.a) - i)
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            pos = res(mid) > 0
            lo = np.where(pos, mid, lo)
            hi = np.where(pos, hi, mid)
        return 0.5 * (lo + hi)

    def voc(self, g=1.0):
        return self.a * math.log(self.iph * g / self.i0 + 1)

    def mpp(self, g=1.0, n=4000):
        """Punto de máxima potencia (V, I, P) por barrido fino."""
        v = np.linspace(0, self.voc(g), n)
        i = self.corriente(v, g)
        p = v * i
        k = int(np.argmax(p))
        return v[k], i[k], p[k]


def ajustar_diodo(pc: PuntoCelula):
    """Ajusta (I0, a, Rs) para que la curva pase por Voc, Isc y el
    punto de máxima potencia y tenga dP/dV = 0 en él."""
    isc, voc, vmp, imp = pc.isc, pc.voc, pc.vmp, pc.imp

    def params(a):
        i0 = isc / math.expm1(voc / a)
        rs = (a * math.log((isc - imp) / i0 + 1) - vmp) / imp
        return i0, rs

    def residuo(a):
        i0, rs = params(a)
        g = i0 / a * math.exp((vmp + imp * rs) / a)
        return g / (1 + g * rs) - imp / vmp

    # a pequeño: Rs grande; a grande: Rs < 0. Se busca en el medio.
    a_hi = _biseccion(lambda a: params(a)[1], 0.01, 1.0)   # Rs = 0
    a = _biseccion(residuo, 0.01, a_hi * 0.999999)
    i0, rs = params(a)
    return Diodo(isc, i0, a, rs)


def potencia_directa(dio: Diodo, n_serie, v_bat, g=1.0):
    """Conexión directa (DET): la cadena de n_serie células trabaja a la
    tensión de la batería. Con la batería por encima de la tensión de
    circuito abierto, el diodo de bloqueo impide que la corriente se
    invierta: la cadena no da nada (caída del diodo despreciada)."""
    return v_bat * max(0.0, float(dio.corriente(v_bat / n_serie, g)[0]))


# ---------------------------------------------------------- batería
@dataclass(frozen=True)
class Bateria:
    """Paquete de celdas 18650 LG MJ1 en s serie y p paralelo."""
    s: int = 2
    p: int = 2
    c_ah: float = 3.35          # capacidad mínima de la hoja
    v_nom: float = 3.635
    v_max: float = 4.20
    v_min: float = 2.50
    masa_kg: float = 0.049      # máximo de la hoja, por celda

    @property
    def energia_wh(self):
        return self.s * self.p * self.c_ah * self.v_nom

    @property
    def masa(self):
        return self.s * self.p * self.masa_kg

    @property
    def wh_kg(self):
        return self.energia_wh / self.masa


T_CARGA_MIN, T_CARGA_MAX = 0.0, 45.0        # °C, hoja de la MJ1
T_DESCARGA_MIN, T_DESCARGA_MAX = -20.0, 60.0
CICLOS_HOJA, RETENCION_HOJA = 400, 0.80


def orbitas_por_anio(h_km):
    return 365.25 * 86400 / periodo(R_T + h_km)


# ------------------------------------------------------ eclipse y Sol
def en_sombra(u_rad, h_km, beta_deg):
    """¿Está en sombra cilíndrica el satélite de argumento de latitud
    u medido desde el punto más cercano al Sol? cos u·cos β <
    −√(1 − (R/r)²) y cos u < 0."""
    r = R_T + h_km
    c = np.cos(u_rad) * math.cos(math.radians(beta_deg))
    return c < -math.sqrt(1 - (R_T / r) ** 2)


# --------------------------------------------- balance órbita a órbita
@dataclass
class Modo:
    nombre: str
    p_w: float                       # consumo del modo, en la carga


@dataclass
class Mision:
    """Satélite para el simulador de balance (los consumos y las
    eficiencias son hipótesis del ejemplo, no de un equipo real)."""
    h_km: float = 500.0
    beta_deg: float = 0.0
    p_luz_w: float = 12.0            # potencia de los paneles al sol
    eta_conv: float = 0.90           # MPPT y conversores, hipótesis
    eta_carga: float = 0.95          # carga y descarga, hipótesis
    bateria: Bateria = field(default_factory=Bateria)
    soc0: float = 1.0


def simular(mis: Mision, consumo, n_orbitas=15, dt_s=30.0):
    """Integra la energía de la batería paso a paso.

    consumo(k_orbita, u_rad, sombra) → W que pide la carga.
    Al sol, la potencia de los paneles (por eta_conv) alimenta la
    carga y el sobrante carga la batería (por eta_carga) hasta
    llenarla; en sombra, la batería da la carga dividida por
    eta_carga. Devuelve tiempos (s), estado de carga (0–1), consumo
    y generación."""
    t_orb = periodo(R_T + mis.h_km)
    pasos = int(round(n_orbitas * t_orb / dt_s))
    e_max = mis.bateria.energia_wh * 3600
    e = mis.soc0 * e_max
    t = np.arange(pasos) * dt_s
    soc = np.empty(pasos)
    gen = np.empty(pasos)
    car = np.empty(pasos)
    for j, tj in enumerate(t):
        u = 2 * math.pi * (tj / t_orb)
        k = int(tj // t_orb)
        sombra = bool(en_sombra(u, mis.h_km, mis.beta_deg))
        p_gen = 0.0 if sombra else mis.p_luz_w * mis.eta_conv
        p_car = consumo(k, u % (2 * math.pi), sombra)
        neto = p_gen - p_car
        if neto >= 0:
            e = min(e_max, e + neto * mis.eta_carga * dt_s)
        else:
            e = e + neto / mis.eta_carga * dt_s
        soc[j], gen[j], car[j] = e / e_max, p_gen, p_car
    return t, soc, car, gen


def balance_orbita(mis: Mision, p_media_w):
    """Energía (Wh) que sobra en una órbita con consumo constante:
    E = P_luz·η·t_luz − P·T con la batería ideal. Negativo: no
    cierra."""
    t_orb = periodo(R_T + mis.h_km)
    f = fraccion_eclipse(mis.h_km, mis.beta_deg)
    return (mis.p_luz_w * mis.eta_conv * (1 - f) * t_orb
            - p_media_w * t_orb) / 3600


def dod_eclipse(mis: Mision, p_w):
    """Profundidad de descarga de un eclipse con consumo p_w."""
    t_orb = periodo(R_T + mis.h_km)
    f = fraccion_eclipse(mis.h_km, mis.beta_deg)
    e_wh = p_w * f * t_orb / 3600 / mis.eta_carga
    return e_wh / mis.bateria.energia_wh
