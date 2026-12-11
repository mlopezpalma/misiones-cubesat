"""Control térmico: entorno radiativo (Sol, albedo e infrarrojo
terrestre), acabados, factores de vista con la Tierra, modelo de un
nodo y modelo nodal de N nodos con calentador de batería.

Unidades SI (W, m, kg, s, K); las temperaturas de salida, en °C cuando
el nombre lo dice (``_c``). Usa misiones/orbita.py sin cambiarlo.

Fuentes (investigacion/fuentes-verificadas.md):
- Constante de Stefan-Boltzmann: valor exacto del SI desde 2019
  (CODATA 2018), σ = 5,670374419·10⁻⁸ W/(m²·K⁴).
- Anderson, B. J., Justus, C. G. y Batts, G. W. (2001), *Guidelines
  for the Selection of Near-Earth Thermal Environment Parameters for
  Spacecraft Design*, NASA/TM-2001-211221, NASA Marshall: irradiancia
  solar de 1414 W/m² (caso caliente) y 1322 W/m² (caso frío); tabla
  4.2.3-3, órbitas de inclinación alta (> 60°), casos «combinados»
  promediados en 90 minutos: caliente, albedo 0,26 y OLR 244 W/m²;
  frío, albedo 0,19 y OLR 218 W/m² (referidos a R_T + 30 km).
- Henninger, J. H. (1984), *Solar Absorptance and Thermal Emittance of
  Some Common Spacecraft Thermal-Control Coatings*, NASA Reference
  Publication 1121, NASA Goddard: tablas de recubrimientos blancos, de
  aluminio anodizado y de metales.
- AZUR SPACE, 3G30-Advanced (6x12), 2026: absortividad ≤ 0,91 del
  conjunto con vidrio de 100 µm (la emisividad no la da la hoja).
"""
import math
from dataclasses import dataclass, field

import numpy as np

from misiones.cubesat import S_SOL
from misiones.energia import en_sombra  # noqa: F401  (sombra cilíndrica)
from misiones.orbita import R_T, periodo

SIGMA = 5.670374419e-8
K0 = 273.15

# Anderson et al. (2001)
ENTORNO = {
    "caliente": {"S": 1414.0, "albedo": 0.26, "olr": 244.0},
    "frio": {"S": 1322.0, "albedo": 0.19, "olr": 218.0},
}

# Henninger (1984), NASA RP-1121: (α solar, ε infrarroja)
ACABADOS = {
    "Pintura blanca Z-93": (0.17, 0.92),
    "Anodizado claro": (0.35, 0.84),
    "Anodizado negro": (0.86, 0.86),
    "Aluminio sin tratar": (0.26, 0.04),
    "Aluminio pulido": (0.16, 0.03),
    "Oro electrodepositado": (0.23, 0.03),
}
ALFA_CELULA = 0.91         # AZUR, con vidrio
EPS_CELULA = 0.85          # HIPÓTESIS del libro: la hoja no la da


# --------------------------------------------------- equilibrio simple
def t_equilibrio(q_abs_w, eps, area_rad_m2):
    """Temperatura (K) a la que un cuerpo radia lo que absorbe:
    ε·σ·A·T⁴ = Q."""
    return (q_abs_w / (eps * SIGMA * area_rad_m2)) ** 0.25


def t_cuerpo_negro_medio(s=S_SOL):
    """Esfera negra (o cuerpo convexo que gira) a 1 ua, lejos de la
    Tierra: πr²·S = 4πr²·σT⁴ → T = (S/4σ)^¼ (Cauchy: ⟨A⟩ = S/4)."""
    return (s / (4 * SIGMA)) ** 0.25


def olr_balance(s, albedo):
    """Infrarrojo medio que emite la Tierra si radia lo que absorbe:
    OLR = (1 − a)·S/4."""
    return (1 - albedo) * s / 4


# ------------------------------------------------- factores de vista
def rho_tierra(h_km):
    """Semiángulo (rad) con que se ve la Tierra desde la altitud h."""
    return math.asin(R_T / (R_T + h_km))


def f_placa_tierra(h_km, psi_deg, n=400):
    """Factor de vista de una placa plana (una cara) a la Tierra
    esférica, con su normal a psi grados del nadir:
    F = (1/π)·∫ máx(0, n·d)·dΩ sobre el cono que ocupa la Tierra.
    Cuadratura del punto medio en (γ, φ)."""
    rho = rho_tierra(h_km)
    psi = math.radians(psi_deg)
    g = (np.arange(n) + 0.5) * rho / n
    ph = (np.arange(2 * n) + 0.5) * math.pi / n
    gg, pp = np.meshgrid(g, ph, indexing="ij")
    c = np.cos(psi) * np.cos(gg) + np.sin(psi) * np.sin(gg) * np.cos(pp)
    integrando = np.maximum(c, 0) * np.sin(gg)
    return float(integrando.sum() * (rho / n) * (math.pi / n) / math.pi)


def f_medio_tierra(h_km):
    """Factor de vista medio de un elemento orientado al azar (igual
    que el de una esfera): (1 − cos ρ)/2."""
    return (1 - math.cos(rho_tierra(h_km))) / 2


def sol_lvlh(u, beta_deg):
    """Dirección del Sol en ejes locales (avance, normal a la órbita,
    cénit) para un satélite en u (0 = mediodía orbital)."""
    b = math.radians(beta_deg)
    return np.array([-math.sin(u) * math.cos(b), math.sin(b),
                     math.cos(u) * math.cos(b)])


# ------------------------------------------------------- un nodo
@dataclass
class UnNodo:
    """Satélite isotermo que gira al azar (Cauchy: área al Sol S/4)."""
    area_m2: float
    masa_kg: float
    cp: float
    alfa: float
    eps: float
    q_int_w: float = 0.0
    h_km: float = 500.0
    beta_deg: float = 0.0
    caso: str = "caliente"

    def cargas(self, u):
        e = ENTORNO[self.caso]
        f = f_medio_tierra(self.h_km)
        q = self.q_int_w + self.eps * e["olr"] * f * self.area_m2
        if not en_sombra(u, self.h_km, self.beta_deg):
            q += self.alfa * e["S"] * self.area_m2 / 4
            # albedo: proporcional al coseno del ángulo cenital del Sol
            # en el punto subsatélite (aproximación habitual)
            cz = math.cos(u) * math.cos(math.radians(self.beta_deg))
            q += (self.alfa * e["albedo"] * e["S"] * f * self.area_m2
                  * max(0.0, cz))
        return q

    def t_estacionaria(self, sol=True):
        """T (K) de equilibrio con el Sol de frente al mediodía orbital
        (sol=True) o en sombra (sol=False)."""
        u = 0.0 if sol else math.pi
        b = self.beta_deg
        if not sol:
            self.beta_deg = 0.0
        q = self.cargas(u)
        self.beta_deg = b
        return t_equilibrio(q, self.eps, self.area_m2)

    def tau_s(self, t_k):
        """Constante de tiempo radiativa C/(4εσAT³)."""
        return self.masa_kg * self.cp / (4 * self.eps * SIGMA
                                         * self.area_m2 * t_k ** 3)

    def simular(self, n_orbitas=6, dt=10.0, t0_k=273.15):
        t_orb = periodo(R_T + self.h_km)
        n = int(n_orbitas * t_orb / dt)
        c = self.masa_kg * self.cp
        ts = np.arange(n) * dt
        temp = np.empty(n)
        t = t0_k
        for j, tj in enumerate(ts):
            u = 2 * math.pi * tj / t_orb

            def d(tt, uu):
                q_rad = self.eps * SIGMA * self.area_m2 * tt ** 4
                return (self.cargas(uu) - q_rad) / c
            du = 2 * math.pi * dt / t_orb
            k1 = d(t, u)
            k2 = d(t + dt * k1 / 2, u + du / 2)
            k3 = d(t + dt * k2 / 2, u + du / 2)
            k4 = d(t + dt * k3, u + du)
            t += dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
            temp[j] = t
        return ts, temp


# ------------------------------------------------------ N nodos
@dataclass
class Nodo:
    nombre: str
    capacidad: float                 # J/K
    area_ext: float = 0.0            # m², superficie exterior
    normal: tuple = (0, 0, 0)        # en ejes (avance, normal, cénit)
    alfa: float = 0.0
    eps: float = 0.0
    q_int: float = 0.0               # W disipados dentro


@dataclass
class ModeloNodal:
    nodos: list
    conduct: dict                    # (i, j) → G en W/K
    radiac: dict = field(default_factory=dict)  # (i, j) → σ·ε·A·F
    h_km: float = 500.0
    beta_deg: float = 0.0
    caso: str = "frio"
    calentador: dict = None    # {"nodo", "p", "t_on_c", "t_off_c"}

    def __post_init__(self):
        self.idx = {n.nombre: i for i, n in enumerate(self.nodos)}
        nad = np.array([0, 0, -1.0])
        self.f_tierra = []
        for n in self.nodos:
            if n.area_ext == 0:
                self.f_tierra.append(0.0)
                continue
            v = np.array(n.normal, float)
            psi = math.degrees(math.acos(max(-1, min(1, v @ nad))))
            self.f_tierra.append(f_placa_tierra(self.h_km, psi, 120))

    def externas(self, u):
        e = ENTORNO[self.caso]
        sombra = en_sombra(u, self.h_km, self.beta_deg)
        s = sol_lvlh(u, self.beta_deg)
        cb = math.cos(math.radians(self.beta_deg))
        cz = max(0.0, math.cos(u) * cb)
        q = np.zeros(len(self.nodos))
        for i, n in enumerate(self.nodos):
            q[i] = n.q_int
            if n.area_ext == 0:
                continue
            f = self.f_tierra[i]
            q[i] += n.eps * e["olr"] * f * n.area_ext
            if not sombra:
                q[i] += n.alfa * e["S"] * n.area_ext * max(
                    0.0, float(np.dot(n.normal, s)))
                q[i] += (n.alfa * e["albedo"] * e["S"] * f * n.area_ext
                         * cz)
        return q

    def derivada(self, t, u, enc):
        q = self.externas(u)
        for i, n in enumerate(self.nodos):
            q[i] -= n.eps * SIGMA * n.area_ext * t[i] ** 4
        for (a, b), g in self.conduct.items():
            i, j = self.idx[a], self.idx[b]
            f = g * (t[j] - t[i])
            q[i] += f
            q[j] -= f
        for (a, b), r in self.radiac.items():
            i, j = self.idx[a], self.idx[b]
            f = r * (t[j] ** 4 - t[i] ** 4)
            q[i] += f
            q[j] -= f
        if self.calentador and enc:
            q[self.idx[self.calentador["nodo"]]] += self.calentador["p"]
        return q / np.array([n.capacidad for n in self.nodos])

    def simular(self, n_orbitas=10, dt=10.0, t0_c=10.0):
        """RK4 con paso dt. Devuelve tiempos (s), temperaturas (°C, una
        columna por nodo) y estado del calentador (0/1)."""
        t_orb = periodo(R_T + self.h_km)
        n = int(n_orbitas * t_orb / dt)
        t = np.full(len(self.nodos), t0_c + K0)
        ts = np.arange(n) * dt
        out = np.empty((n, len(self.nodos)))
        cal = np.zeros(n)
        enc = False
        du = 2 * math.pi * dt / t_orb
        for j, tj in enumerate(ts):
            u = 2 * math.pi * tj / t_orb
            if self.calentador:
                tb = t[self.idx[self.calentador["nodo"]]] - K0
                if tb < self.calentador["t_on_c"]:
                    enc = True
                elif tb > self.calentador["t_off_c"]:
                    enc = False
            k1 = self.derivada(t, u, enc)
            k2 = self.derivada(t + dt * k1 / 2, u + du / 2, enc)
            k3 = self.derivada(t + dt * k2 / 2, u + du / 2, enc)
            k4 = self.derivada(t + dt * k3, u + du, enc)
            t = t + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
            out[j] = t - K0
            cal[j] = enc
        return ts, out, cal


def g_conduccion(k, area_m2, longitud_m):
    """Conductancia de una pieza de sección A y longitud L: k·A/L."""
    return k * area_m2 / longitud_m
