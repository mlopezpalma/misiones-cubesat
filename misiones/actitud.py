"""Actitud: representación, dinámica, pares, campo magnético,
determinación (TRIAD, QUEST, MEKF) y control B-dot.

Convenio del libro (capítulos 12 y 13), el mismo en todo el código:
- Cuaternión q = (q0, q1, q2, q3), escalar PRIMERO, producto de
  Hamilton. q = (cos(θ/2), sen(θ/2)·e) gira θ alrededor del eje e.
- La actitud q lleva los ejes inerciales a los del cuerpo: las
  columnas de R(q) son los ejes del cuerpo escritos en inercial. Un
  vector se pasa de inercial a cuerpo con la matriz de actitud
  A(q) = R(q)ᵀ: v_c = A·v_i.
- ω son las componentes de la velocidad angular en ejes del cuerpo, y
  q̇ = ½·q ⊗ (0, ω).
Markley y Crassidis (2014) usan el escalar al final; sus A(q) y la
nuestra coinciden componente a componente si se reordena q.

Fuentes (investigacion/fuentes-verificadas.md):
- Markley, F. L. y Crassidis, J. L. (2014). Fundamentals of Spacecraft
  Attitude Determination and Control. Springer.
  doi:10.1007/978-1-4939-0802-8.
- Black (1964), AIAA J. 2(7), 1350-1351, doi:10.2514/3.2555 (TRIAD);
  Wahba (1965), SIAM Rev. 7(3), 409, doi:10.1137/1007077; Shuster y
  Oh (1981), J. Guid. Control 4(1), 70-77, doi:10.2514/3.19717 (QUEST);
  Lefferts, Markley y Shuster (1982), JGCD 5(5), 417-429,
  doi:10.2514/3.56190 (filtro de Kalman multiplicativo).
- Stickler y Alfriend (1976), J. Spacecr. Rockets 13(5), 282-287,
  doi:10.2514/3.57089 (control magnético elemental, B-dot).
- IGRF-14 (IAGA, nov. 2024), coeficientes de grado 1 para 2025,0 en nT:
  g10 = −29 350,0; g11 = −1 410,3; h11 = 4 545,5 (igrf14coeffs.txt de
  NOAA NCEI, consultado el 2026-12-10), con radio de referencia
  a = 6371,2 km (página del IGRF de NOAA NCEI). Solo el dipolo: es un
  modelo del libro, no el IGRF completo.
"""
import math

import numpy as np

from misiones.orbita import MU, OMEGA_T, R_T

# ---------------------------------------------------------------
# Cuaterniones y matrices de rotación
# ---------------------------------------------------------------


def q_normal(q):
    q = np.asarray(q, float)
    return q / np.linalg.norm(q)


def q_eje_angulo(eje, ang_rad):
    e = np.asarray(eje, float)
    e = e / np.linalg.norm(e)
    return np.r_[math.cos(ang_rad / 2), math.sin(ang_rad / 2) * e]


def q_conj(q):
    return np.r_[q[0], -q[1], -q[2], -q[3]]


def q_mult(p, q):
    """Producto de Hamilton p ⊗ q (escalar primero)."""
    p0, pv = p[0], np.asarray(p[1:])
    q0, qv = q[0], np.asarray(q[1:])
    return np.r_[p0 * q0 - pv @ qv,
                 p0 * qv + q0 * pv + np.cross(pv, qv)]


def cruz(v):
    """Matriz [v×]: cruz(v) @ w = v × w."""
    x, y, z = v
    return np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]], float)


def q_a_R(q):
    """Matriz de rotación activa R(q) (gira vectores con q)."""
    q = q_normal(q)
    s, v = q[0], q[1:]
    return ((s * s - v @ v) * np.eye(3) + 2 * np.outer(v, v)
            + 2 * s * cruz(v))


def actitud(q):
    """Matriz de actitud A = R(q)ᵀ: de inercial a cuerpo."""
    return q_a_R(q).T


def R_a_q(R):
    """Cuaternión de una matriz de rotación (método de Shepperd:
    elige la mayor de las cuatro diagonales para no dividir por un
    número pequeño). Devuelve q con q0 ≥ 0."""
    R = np.asarray(R, float)
    t = np.trace(R)
    d = [t, R[0, 0], R[1, 1], R[2, 2]]
    i = int(np.argmax(d))
    if i == 0:
        s = 2 * math.sqrt(1 + t)
        q = [s / 4, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s,
             (R[1, 0] - R[0, 1]) / s]
    elif i == 1:
        s = 2 * math.sqrt(1 + 2 * R[0, 0] - t)
        q = [(R[2, 1] - R[1, 2]) / s, s / 4, (R[0, 1] + R[1, 0]) / s,
             (R[0, 2] + R[2, 0]) / s]
    elif i == 2:
        s = 2 * math.sqrt(1 + 2 * R[1, 1] - t)
        q = [(R[0, 2] - R[2, 0]) / s, (R[0, 1] + R[1, 0]) / s, s / 4,
             (R[1, 2] + R[2, 1]) / s]
    else:
        s = 2 * math.sqrt(1 + 2 * R[2, 2] - t)
        q = [(R[1, 0] - R[0, 1]) / s, (R[0, 2] + R[2, 0]) / s,
             (R[1, 2] + R[2, 1]) / s, s / 4]
    q = np.array(q)
    return q if q[0] >= 0 else -q


def rot(eje, ang):
    """Rotación activa elemental alrededor de x (0), y (1) o z (2)."""
    c, s = math.cos(ang), math.sin(ang)
    if eje == 0:
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if eje == 1:
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def euler321_a_R(guinada, cabeceo, alabeo):
    """R = Rz(ψ)·Ry(θ)·Rx(φ): secuencia 3-2-1 (guiñada, cabeceo,
    alabeo), en radianes."""
    return rot(2, guinada) @ rot(1, cabeceo) @ rot(0, alabeo)


def R_a_euler321(R):
    """Ángulos 3-2-1 de una matriz. Singular con cabeceo = ±90°."""
    cab = -math.asin(max(-1.0, min(1.0, R[2, 0])))
    gui = math.atan2(R[1, 0], R[0, 0])
    ala = math.atan2(R[2, 1], R[2, 2])
    return gui, cab, ala


def angulo_entre(q1, q2):
    """Ángulo de la rotación que lleva q1 a q2, en radianes."""
    d = q_mult(q_conj(q_normal(q1)), q_normal(q2))
    return 2 * math.atan2(np.linalg.norm(d[1:]), abs(d[0]))


# ---------------------------------------------------------------
# Sólido rígido
# ---------------------------------------------------------------


def inercia_caja(m, a, b, c):
    """Tensor de inercia (kg·m²) de una caja homogénea de lados a, b,
    c (m) en sus ejes principales."""
    return np.diag([m * (b * b + c * c) / 12, m * (a * a + c * c) / 12,
                    m * (a * a + b * b) / 12])


def derivadas(q, w, I, par=np.zeros(3)):
    """q̇ = ½ q ⊗ (0, ω); I·ω̇ = −ω × (I·ω) + τ (Euler)."""
    dq = 0.5 * q_mult(q, np.r_[0.0, w])
    dw = np.linalg.solve(I, par - np.cross(w, I @ w))
    return dq, dw


def paso_rk4(q, w, I, dt, par_fn=None, t=0.0):
    """Un paso de Runge-Kutta 4 de la actitud y la velocidad angular.
    par_fn(t, q, w) da el par en ejes del cuerpo (N·m)."""
    def f(tt, qq, ww):
        p = par_fn(tt, qq, ww) if par_fn else np.zeros(3)
        return derivadas(qq, ww, I, p)
    k1q, k1w = f(t, q, w)
    k2q, k2w = f(t + dt / 2, q + dt / 2 * k1q, w + dt / 2 * k1w)
    k3q, k3w = f(t + dt / 2, q + dt / 2 * k2q, w + dt / 2 * k2w)
    k4q, k4w = f(t + dt, q + dt * k3q, w + dt * k3w)
    q = q + dt / 6 * (k1q + 2 * k2q + 2 * k3q + k4q)
    w = w + dt / 6 * (k1w + 2 * k2w + 2 * k3w + k4w)
    return q_normal(q), w


def energia(w, I):
    return 0.5 * w @ I @ w


def momento(q, w, I):
    """Momento angular en ejes inerciales: R(q)·I·ω."""
    return q_a_R(q) @ (I @ w)


def giro_libre(I, w0, t_fin, dt, q0=(1, 0, 0, 0)):
    """Integra el movimiento sin pares. Devuelve t, q, ω."""
    n = int(round(t_fin / dt))
    q, w = q_normal(q0), np.asarray(w0, float)
    T, Q, W = [0.0], [q], [w]
    for k in range(n):
        q, w = paso_rk4(q, w, I, dt)
        T.append((k + 1) * dt)
        Q.append(q)
        W.append(w)
    return np.array(T), np.array(Q), np.array(W)


# ---------------------------------------------------------------
# Pares perturbadores (N·m), en ejes del cuerpo
# ---------------------------------------------------------------
C_LUZ = 299792458.0         # m/s


def par_gradiente(I, r_cuerpo_km):
    """τ = 3μ/r³ · r̂ × (I·r̂), con r̂ el vector Tierra-satélite en
    ejes del cuerpo (Markley y Crassidis, 2014, § 3.3)."""
    r = np.asarray(r_cuerpo_km, float) * 1e3
    rn = np.linalg.norm(r)
    u = r / rn
    return 3 * MU * 1e9 / rn ** 3 * np.cross(u, I @ u)


def par_gradiente_max(I, h_km):
    """Máximo de τ_gg para órbita circular: 3μ/(2r³)·ΔI, con ΔI la
    mayor diferencia de momentos principales (a 45° del vertical)."""
    r = (R_T + h_km) * 1e3
    d = np.diag(I)
    return 1.5 * MU * 1e9 / r ** 3 * (d.max() - d.min())


def par_magnetico(m_dipolo, b_tesla):
    """τ = m × B (m en A·m², B en T)."""
    return np.cross(m_dipolo, b_tesla)


def par_aero_max(rho, v_ms, area_m2, brazo_m, cd=2.2):
    """Cota del par aerodinámico: ½ρv²·C_D·A·d, con d la distancia
    entre el centro de presiones y el de masas."""
    return 0.5 * rho * v_ms ** 2 * cd * area_m2 * brazo_m


def par_solar_max(area_m2, brazo_m, reflect=0.6, s=1360.8):
    """Cota del par de presión de radiación: (S/c)·(1 + ρ_r)·A·d,
    con la luz perpendicular y reflectividad especular ρ_r."""
    return s / C_LUZ * (1 + reflect) * area_m2 * brazo_m


# ---------------------------------------------------------------
# Campo magnético: dipolo del IGRF-14 (2025,0)
# ---------------------------------------------------------------
G10, G11, H11 = -29350.0, -1410.3, 4545.5     # nT
A_IGRF = 6371.2                                # km, radio de referencia
B0_T = math.sqrt(G10 ** 2 + G11 ** 2 + H11 ** 2) * 1e-9
# Dirección del momento dipolar terrestre en ECEF (apunta al sur)
M_HAT = np.array([G11, H11, G10]) * 1e-9 / B0_T


def campo_dipolo_mod(h_km, polo=False):
    """|B| (T) del dipolo a la altitud h sobre el ecuador magnético
    (o sobre el polo, el doble)."""
    return (2 if polo else 1) * B0_T * (A_IGRF / (R_T + h_km)) ** 3


def polo_dipolo_deg():
    """Latitud y longitud del polo boreal del dipolo (geomagnético)."""
    n = -M_HAT
    return (math.degrees(math.asin(n[2])),
            math.degrees(math.atan2(n[1], n[0])))


def campo_dipolo_ecef(r_km):
    """B (T) en ECEF: B0·(a/r)³·[3(m̂·r̂)r̂ − m̂], a = 6371,2 km."""
    r = np.asarray(r_km, float)
    rn = np.linalg.norm(r)
    u = r / rn
    return B0_T * (A_IGRF / rn) ** 3 * (3 * (M_HAT @ u) * u - M_HAT)


def orbita_circular(h_km, inc_rad, t, raan=0.0, u0=0.0):
    """Posición ECI (km) de una órbita circular en el instante t (s)."""
    r = R_T + h_km
    n = math.sqrt(MU / r ** 3)
    u = u0 + n * t
    p = np.array([math.cos(u), math.sin(u), 0.0]) * r
    return rot(2, raan) @ rot(0, inc_rad) @ p


def campo_eci(h_km, inc_rad, t, theta0=0.0, raan=0.0):
    """Posición ECI (km) y B (T) en ECI del dipolo, con la Tierra
    girando a Ω⊕ desde el ángulo θ0."""
    r = orbita_circular(h_km, inc_rad, t, raan)
    th = theta0 + OMEGA_T * t
    Rz = rot(2, th)                 # ECEF → ECI
    b = Rz @ campo_dipolo_ecef(Rz.T @ r)
    return r, b


# ---------------------------------------------------------------
# Determinación: TRIAD y QUEST
# ---------------------------------------------------------------


def _triada(a, b):
    t1 = a / np.linalg.norm(a)
    t2 = np.cross(a, b)
    t2 /= np.linalg.norm(t2)
    return np.column_stack([t1, t2, np.cross(t1, t2)])


def triad(b1, b2, r1, r2):
    """Matriz de actitud A (inercial → cuerpo) con dos vectores
    medidos en el cuerpo (b) y conocidos en inercial (r). El primero
    se respeta exactamente: ponlo el más preciso."""
    return _triada(np.asarray(b1, float), np.asarray(b2, float)) @ \
        _triada(np.asarray(r1, float), np.asarray(r2, float)).T


def _perfil(b, r, w):
    B = sum(wi * np.outer(bi, ri) for bi, ri, wi in zip(b, r, w))
    z = sum(wi * np.cross(bi, ri) for bi, ri, wi in zip(b, r, w))
    return B, B + B.T, np.trace(B), z


def davenport(b, r, w):
    """Solución exacta del problema de Wahba (método q de Davenport):
    autovector del mayor autovalor de K. Devuelve q del libro."""
    B, S, s, z = _perfil(b, r, w)
    K = np.zeros((4, 4))
    K[:3, :3] = S - s * np.eye(3)
    K[:3, 3] = K[3, :3] = z
    K[3, 3] = s
    val, vec = np.linalg.eigh(K)
    v = vec[:, -1]                  # (q1, q2, q3, q0)
    q = np.r_[v[3], v[:3]]
    return q if q[0] >= 0 else -q


def quest(b, r, w, iter_max=10, tol=1e-12):
    """QUEST (Shuster y Oh, 1981): λmax por Newton desde Σw y vector
    de Gibbs y = [(λ+σ)I − S]⁻¹z. Falla cerca de giros de 180°."""
    B, S, s, z = _perfil(b, r, w)
    adjS = np.linalg.det(S) * np.linalg.inv(S) if abs(
        np.linalg.det(S)) > 1e-300 else _adj(S)
    a = s * s - np.trace(adjS)
    bb = s * s + z @ z
    c = np.linalg.det(S) + z @ S @ z
    d = z @ S @ S @ z
    lam = float(sum(w))
    for _ in range(iter_max):
        f = (lam ** 4 - (a + bb) * lam ** 2 - c * lam
             + (a * bb + c * s - d))
        df = 4 * lam ** 3 - 2 * (a + bb) * lam - c
        paso = f / df
        lam -= paso
        if abs(paso) < tol:
            break
    y = np.linalg.solve((lam + s) * np.eye(3) - S, z)
    q = np.r_[1.0, y] / math.sqrt(1 + y @ y)
    return q, lam


def _adj(M):
    c = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            m = np.delete(np.delete(M, i, 0), j, 1)
            c[j, i] = (-1) ** (i + j) * np.linalg.det(m)
    return c


def q_de_actitud(A):
    """q del libro a partir de la matriz de actitud A = R(q)ᵀ."""
    return R_a_q(np.asarray(A).T)


# ---------------------------------------------------------------
# Filtro de Kalman multiplicativo (MEKF), giróscopo + vectores
# ---------------------------------------------------------------


class MEKF:
    """Estado: q̂ (cuaternión) y β̂ (sesgo del giróscopo, rad/s).
    Error: δθ (3) en ejes del cuerpo, con q = q̂ ⊗ (1, δθ/2), y δβ (3).
    sv: ruido angular del giróscopo (rad/s/√Hz); su: paseo del sesgo
    (rad/s^1,5)."""

    def __init__(self, q0, beta0, P0, sv, su):
        self.q = q_normal(q0)
        self.beta = np.asarray(beta0, float)
        self.P = np.asarray(P0, float)
        self.sv, self.su = sv, su

    def propagar(self, w_med, dt):
        w = np.asarray(w_med) - self.beta
        ang = np.linalg.norm(w) * dt
        if ang > 0:
            self.q = q_normal(q_mult(self.q, q_eje_angulo(w, ang)))
        F = np.zeros((6, 6))
        F[:3, :3] = -cruz(w)
        F[:3, 3:] = -np.eye(3)
        Phi = np.eye(6) + F * dt + 0.5 * (F @ F) * dt * dt
        Q = np.zeros((6, 6))
        Q[:3, :3] = (self.sv ** 2 * dt
                     + self.su ** 2 * dt ** 3 / 3) * np.eye(3)
        Q[:3, 3:] = Q[3:, :3] = -self.su ** 2 * dt ** 2 / 2 * np.eye(3)
        Q[3:, 3:] = self.su ** 2 * dt * np.eye(3)
        self.P = Phi @ self.P @ Phi.T + Q

    def actualizar(self, b_med, r_ref, sigma):
        """Una medida de vector unitario b = A·r + ruido (rad)."""
        A = actitud(self.q)
        bh = A @ r_ref
        H = np.zeros((3, 6))
        H[:, :3] = cruz(bh)
        Rm = sigma ** 2 * np.eye(3)
        S = H @ self.P @ H.T + Rm
        K = self.P @ H.T @ np.linalg.pinv(S)
        dx = K @ (np.asarray(b_med) - bh)
        self.q = q_normal(q_mult(self.q, np.r_[1.0, dx[:3] / 2]))
        self.beta = self.beta + dx[3:]
        IKH = np.eye(6) - K @ H
        self.P = IKH @ self.P @ IKH.T + K @ Rm @ K.T


# ---------------------------------------------------------------
# Control: B-dot
# ---------------------------------------------------------------


def bdot(b_ahora, b_antes, dt, k, m_max):
    """m = −k·Ḃ (cuerpo), saturado eje a eje en ±m_max (A·m²)."""
    bd = (np.asarray(b_ahora) - np.asarray(b_antes)) / dt
    return np.clip(-k * bd, -m_max, m_max)


def simular_bdot(I, w0, h_km, inc_deg, t_fin, k, m_max, dt=1.0,
                 dt_ctrl=1.0, q0=(1, 0, 0, 0), ruido_t=0.0, semilla=2026,
                 theta0=0.0, cada=10):
    """Simula la estabilización tras la separación: magnetómetro
    (ruido gaussiano ruido_t en T), ley B-dot y magnetopares. El par
    se mantiene constante durante cada periodo de control. Devuelve
    un diccionario con t, |ω|, ω, m y B en ejes del cuerpo (cada
    `cada` pasos)."""
    rng = np.random.default_rng(semilla)
    inc = math.radians(inc_deg)
    q, w = q_normal(q0), np.asarray(w0, float)
    m = np.zeros(3)
    b_prev = None
    n = int(round(t_fin / dt))
    paso_ctrl = max(1, int(round(dt_ctrl / dt)))
    sal = {"t": [], "w": [], "wn": [], "m": [], "b": []}
    for k_paso in range(n + 1):
        t = k_paso * dt
        _, b_i = campo_eci(h_km, inc, t, theta0)
        b_c = actitud(q) @ b_i
        if k_paso % paso_ctrl == 0:
            b_med = b_c + rng.normal(0, ruido_t, 3) if ruido_t else b_c
            if b_prev is not None:
                m = bdot(b_med, b_prev, dt_ctrl, k, m_max)
            b_prev = b_med
        if k_paso % cada == 0:
            sal["t"].append(t)
            sal["w"].append(w.copy())
            sal["wn"].append(float(np.linalg.norm(w)))
            sal["m"].append(m.copy())
            sal["b"].append(b_c)
        if k_paso == n:
            break
        mm = m.copy()

        def par(tt, qq, ww, mm=mm):
            _, bi = campo_eci(h_km, inc, tt, theta0)
            return np.cross(mm, actitud(qq) @ bi)
        q, w = paso_rk4(q, w, I, dt, par, t)
    return {k_: np.array(v) for k_, v in sal.items()}
