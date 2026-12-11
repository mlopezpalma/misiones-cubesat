"""El lanzamiento: cargas cuasiestáticas, vibración aleatoria, choque y
separación del dispensador.

Unidades SI salvo que el nombre diga otra cosa; aceleraciones en g
cuando se habla de perfiles de ensayo (así los dan las normas).

Fuentes (investigacion/fuentes-verificadas.md):
- NASA GSFC-STD-7000B (GEVS), 28 de abril de 2021: tabla 2.4-3
  (vibración aleatoria generalizada de componentes de 22,7 kg o
  menos: calificación 0,026 g²/Hz a 20 Hz, +6 dB/oct hasta 50 Hz,
  0,16 g²/Hz de 50 a 800 Hz, −6 dB/oct hasta 2000 Hz, 14,1 grms;
  aceptación con la mitad de ASD, 10,0 grms), tabla 2.4-4 (mano de
  obra, 6,8 grms), tabla 2.2-2 (factores y duraciones) y tabla 2.2-3
  (factores de seguridad: metálicos, fluencia 1,25 estático y 1,6
  aleatorio; rotura 1,4 y 1,8; pico de 3σ).
- Miles, J. W. (1954), «On Structural Fatigue Under Random Loading»,
  J. Aeronautical Sciences 21(11), 753-762, doi:10.2514/8.3199.
- Ecuaciones de Clohessy-Wiltshire (Hill) para el movimiento relativo
  en una órbita circular: Vallado, 4.ª ed. (2013), cap. 6.
"""
import math

import numpy as np

G0 = 9.80665                    # m/s², gravedad normal
DB_OCT = 10 * math.log10(2)     # dB por octava de una pendiente f¹

# Perfiles: lista de (f_Hz, ASD g²/Hz) en los puntos de quiebra; entre
# ellos la ASD es una recta en ejes log-log (pendiente en dB/octava).
GEVS_CALIF = [(20, 0.026), (50, 0.16), (800, 0.16), (2000, 0.026)]
GEVS_ACEPT = [(20, 0.013), (50, 0.08), (800, 0.08), (2000, 0.013)]
GEVS_MANO_OBRA = [(20, 0.01), (80, 0.04), (500, 0.04), (2000, 0.01)]
FS_ALEATORIO = {"fluencia": 1.6, "rotura": 1.8}    # metálicos, GEVS
FS_ESTATICO = {"fluencia": 1.25, "rotura": 1.4}


def pendiente_db_oct(f1, a1, f2, a2):
    """Pendiente de un tramo en dB/octava."""
    return 10 * math.log10(a2 / a1) / math.log2(f2 / f1)


def asd(perfil, f):
    """ASD (g²/Hz) del perfil a la frecuencia f, interpolando en
    log-log. Fuera del perfil, cero. Acepta arrays."""
    f = np.asarray(f, float)
    lf = np.log10([p[0] for p in perfil])
    la = np.log10([p[1] for p in perfil])
    out = 10 ** np.interp(np.log10(np.clip(f, 1e-9, None)), lf, la)
    dentro = (f >= perfil[0][0]) & (f <= perfil[-1][0])
    return np.where(dentro, out, 0.0)


def grms(perfil):
    """Valor eficaz (g) de un perfil: √∫ASD df, exacto por tramos.

    En un tramo ASD = a₁·(f/f₁)ⁿ, la integral es
    a₁·f₁/(n + 1)·[(f₂/f₁)ⁿ⁺¹ − 1], o a₁·f₁·ln(f₂/f₁) si n = −1."""
    total = 0.0
    for (f1, a1), (f2, a2) in zip(perfil, perfil[1:]):
        n = math.log(a2 / a1) / math.log(f2 / f1)
        if abs(n + 1) < 1e-9:
            total += a1 * f1 * math.log(f2 / f1)
        else:
            total += a1 * f1 / (n + 1) * ((f2 / f1) ** (n + 1) - 1)
    return math.sqrt(total)


def miles(fn, q, asd_fn):
    """Respuesta eficaz (g) de un oscilador de 1 GDL con frecuencia
    propia fn y factor de calidad Q a una base con ASD plana asd_fn
    alrededor de fn: √(π/2·fn·Q·ASD) (Miles, 1954)."""
    return math.sqrt(math.pi / 2 * fn * q * asd_fn)


def transmisibilidad2(f, fn, q):
    """|H|² de la aceleración absoluta de la masa respecto a la de la
    base para un oscilador con amortiguamiento viscoso, ζ = 1/(2Q)."""
    r = np.asarray(f, float) / fn
    z = 1 / (2 * q)
    num = 1 + (2 * z * r) ** 2
    return num / ((1 - r * r) ** 2 + (2 * z * r) ** 2)


def respuesta_rms(perfil, fn, q, n=20000):
    """Respuesta eficaz exacta (g): √∫|H|²·ASD df, por integración
    numérica en una rejilla logarítmica fina."""
    f = np.geomspace(perfil[0][0], perfil[-1][0], n)
    y = transmisibilidad2(f, fn, q) * asd(perfil, f)
    return math.sqrt(np.trapezoid(y, f))


def senal_aleatoria(perfil, duracion_s, fs_hz, semilla=2026):
    """Aceleración (g) de una señal gaussiana estacionaria con la ASD
    del perfil: en cada frecuencia, una sinusoide de amplitud
    √(2·ASD·Δf) con fase aleatoria, y FFT inversa. semilla: un entero
    o un np.random.Generator ya creado. Devuelve (t, a)."""
    rng = (semilla if isinstance(semilla, np.random.Generator)
           else np.random.default_rng(semilla))
    n = int(duracion_s * fs_hz)
    f = np.fft.rfftfreq(n, 1 / fs_hz)
    df = f[1] - f[0]
    amp = np.sqrt(asd(perfil, f) * df / 2) * n
    fase = rng.uniform(0, 2 * math.pi, len(f))
    a = np.fft.irfft(amp * np.exp(1j * fase), n)
    return np.arange(n) / fs_hz, a


def respuesta_temporal(t, a_base, fn, q):
    """Aceleración absoluta (g) de la masa de un oscilador de 1 GDL
    sobre una base que se mueve con a_base, integrando en el tiempo
    la ecuación del movimiento relativo z'' + 2ζω·z' + ω²·z = −a_base
    con el integrador exacto de un sistema lineal (scipy.signal)."""
    from scipy import signal
    w = 2 * math.pi * fn
    z = 1 / (2 * q)
    # salida: aceleración absoluta = −(2ζω·z' + ω²·z)
    sis = signal.StateSpace([[0, 1], [-w * w, -2 * z * w]], [[0], [-1]],
                            [[-w * w, -2 * z * w]], [[0]])
    _, y, _ = signal.lsim(sis, a_base, t)
    return y


def srs(t, a, frecuencias, q=10.0):
    """Espectro de respuesta al choque (máximo absoluto de la
    aceleración de osciladores de 1 GDL con factor Q), en g."""
    return np.array([np.max(np.abs(respuesta_temporal(t, a, fn, q)))
                     for fn in frecuencias])


def medio_seno(pico_g, duracion_s, fs_hz=200000.0, total_s=0.02):
    """Pulso de medio seno de pico y duración dados, con ceros
    después para ver la respuesta libre."""
    t = np.arange(int(total_s * fs_hz)) / fs_hz
    a = np.where(t < duracion_s,
                 pico_g * np.sin(math.pi * t / duracion_s), 0.0)
    return t, a


def margen(admisible, actuante, fs):
    """Margen MS = admisible/(FS·actuante) − 1 (positivo: cumple)."""
    return admisible / (fs * actuante) - 1


def cw(dv_radial, dv_along, n_rad_s, t_s):
    """Posición relativa (radial x, a lo largo de la órbita y), en m,
    de un objeto separado con un impulso (m/s) desde un punto de una
    órbita circular de movimiento medio n (Clohessy-Wiltshire)."""
    n, t = n_rad_s, np.asarray(t_s, float)
    s, c = np.sin(n * t), np.cos(n * t)
    x = dv_radial / n * s + 2 * dv_along / n * (1 - c)
    y = 2 * dv_radial / n * (c - 1) + dv_along / n * (4 * s - 3 * n * t)
    return x, y


def velocidad_resorte(k_n_m, carrera_m, masa_kg):
    """Velocidad de salida (m/s) si toda la energía del muelle,
    ½k·x², pasa al satélite (sin rozamiento en los raíles)."""
    return carrera_m * math.sqrt(k_n_m / masa_kg)
