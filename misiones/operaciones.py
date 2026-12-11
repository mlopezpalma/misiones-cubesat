"""Segmento terreno y operaciones: volumen de datos por paso, cola de
datos a bordo, telemetría sintética con anomalías inyectadas y las
herramientas de diagnóstico del operador (límites con persistencia,
falsas alarmas, tendencias, sensores atascados y reinicios).

Unidades: s, V, A, W, Wh, °C, bit y byte salvo que el nombre diga otra
cosa. TODO lo que genera este módulo es SINTÉTICO: el modelo del
satélite (batería, consumos, temperaturas) es una hipótesis didáctica,
no el de un satélite real.

Fuentes (investigacion/fuentes-verificadas.md):
- Fallo de LightSail (2015): un archivo de balizas que crece hasta
  32 MB bloquea el ordenador; un reinicio lo vacía (The Planetary
  Society, 26 may 2015). El escenario «memoria» lo imita.
- Probabilidad de cola de la normal: Q(k) = ½·erfc(k/√2).
"""
import hashlib
import math

import numpy as np

# ------------------------------------------------ datos por paso
def bytes_por_paso(duracion_s, tasa_bps, eficiencia=0.7, t_adq_s=30.0):
    """Bytes útiles que baja un paso: (duración − adquisición) · tasa ·
    eficiencia / 8. La eficiencia cubre cabeceras, codificación y
    repeticiones (hipótesis)."""
    util = max(0.0, duracion_s - t_adq_s)
    return util * tasa_bps * eficiencia / 8


def cola(generado, capacidad, inicial=0.0):
    """Datos pendientes a bordo al final de cada periodo: la cola crece
    con lo generado y baja con lo que se descarga, sin ser negativa."""
    q, out = inicial, []
    for g, c in zip(generado, capacidad):
        q = max(0.0, q + g - c)
        out.append(q)
    return np.array(out)


# ------------------------------------------------ vigilancia
def q_normal(k):
    """P(Z > k) de una normal tipificada: ½·erfc(k/√2)."""
    return 0.5 * math.erfc(k / math.sqrt(2))


def falsas_alarmas_dia(k, muestras_dia, persistencia=1,
                       dos_lados=False):
    """Falsas alarmas esperadas al día de un límite a k·σ de la media
    con ruido gaussiano independiente: hace falta que «persistencia»
    muestras seguidas lo superen. Una racha empieza en una muestra
    que supera el límite precedida de una que no:
    n·(1 − p)·pᴺ."""
    p = q_normal(k) * (2 if dos_lados else 1)
    return muestras_dia * (1 - p) * p ** persistencia


def alarmas(x, lim_inf=-np.inf, lim_sup=np.inf, persistencia=1):
    """Índices en que salta una alarma: la muestra es la última de
    «persistencia» muestras seguidas fuera de [lim_inf, lim_sup], y
    la anterior racha había terminado."""
    fuera = (np.asarray(x) < lim_inf) | (np.asarray(x) > lim_sup)
    out, racha = [], 0
    for i, f in enumerate(fuera):
        racha = racha + 1 if f else 0
        if racha == persistencia:
            out.append(i)
    return out


def tendencia(t, y):
    """Recta de mínimos cuadrados y = a + b·t con el error típico de la
    pendiente. Devuelve (a, b, eb)."""
    t, y = np.asarray(t, float), np.asarray(y, float)
    tm, ym = t.mean(), y.mean()
    sxx = ((t - tm) ** 2).sum()
    b = ((t - tm) * (y - ym)).sum() / sxx
    a = ym - b * tm
    res = y - a - b * t
    s2 = (res ** 2).sum() / (len(t) - 2)
    return a, b, math.sqrt(s2 / sxx)


def cruce(a, b, limite):
    """Instante en que la recta a + b·t llega al límite (o inf)."""
    if b == 0 or (limite - a) / b < 0:
        return math.inf
    return (limite - a) / b


def atascado(x, ventana=30, tol=1e-6):
    """Índice de la primera ventana en que la señal no varía (desviación
    típica < tol): un sensor real siempre tiene ruido."""
    x = np.asarray(x, float)
    for i in range(0, len(x) - ventana + 1):
        if x[i:i + ventana].std() < tol:
            return i
    return None


def reinicios(uptime):
    """Índices en que el contador de tiempo encendido vuelve atrás."""
    u = np.asarray(uptime)
    return list(np.nonzero(np.diff(u) < 0)[0] + 1)


# ------------------------------------------------ satélite sintético
ESCENARIOS = ("nominal", "bateria", "sensor", "memoria", "calentador")
PERIODO_S = 94.6 * 60       # 500 km (capítulo 20)
F_ECLIPSE = 0.378           # β = 0 a 500 km (capítulo 1)


def escenario_de_codigo(codigo):
    """Escenario oculto que corresponde a un código (lo da el tutor):
    el estudiante no sabe cuál es hasta que lo revela."""
    h = hashlib.sha256(codigo.strip().upper().encode()).digest()
    return ESCENARIOS[h[0] % len(ESCENARIOS)]


def telemetria(dias, escenario, rng, dt_s=60.0, inicio_anomalia_d=2.0):
    """Telemetría de mantenimiento cada dt_s durante «dias» días.

    Modelo (hipótesis): batería de 2 celdas de ion-litio, 20 Wh;
    paneles 4,5 W al sol; consumo 2,0 W; tensión en vacío
    6,6 + 1,6·SoC V y resistencia interna 0,15 Ω; temperaturas con
    una oscilación orbital. Las anomalías empiezan en
    inicio_anomalia_d (días)."""
    n = int(dias * 86400 / dt_s)
    t = np.arange(n) * dt_s
    fase = (t % PERIODO_S) / PERIODO_S
    sol = fase < 1 - F_ECLIPSE
    cap_wh = np.full(n, 20.0)
    p_carga = np.full(n, 2.0)
    t0 = inicio_anomalia_d * 86400
    an = t >= t0
    if escenario == "bateria":            # pérdida de capacidad
        cap_wh = 20.0 - 2.5 * np.clip((t - t0) / 86400, 0, None)
        cap_wh = np.clip(cap_wh, 4.0, None)
    if escenario == "calentador":         # calentador atascado
        p_carga = p_carga + 1.2 * an
    soc = np.empty(n)
    s = 0.8
    for i in range(n):
        p = (4.5 if sol[i] else 0.0) - p_carga[i]
        s = min(1.0, max(0.0, s + p * dt_s / 3600 / cap_wh[i]))
        soc[i] = s
    v_oc = 6.6 + 1.6 * soc
    i_bat = np.where(sol, 4.5 - p_carga, -p_carga) / v_oc
    v = v_oc + 0.15 * i_bat + rng.normal(0, 0.01, n)
    t_bat = (12 + 6 * np.sin(2 * np.pi * fase)
             + rng.normal(0, 0.3, n))
    t_obc = (22 + 4 * np.sin(2 * np.pi * fase - 0.5)
             + rng.normal(0, 0.3, n))
    if escenario == "calentador":
        t_bat = t_bat + 18 * (1 - np.exp(-np.clip(t - t0, 0, None)
                                         / 20000.0))
    if escenario == "sensor":             # el sensor se congela
        k = int(np.argmax(an))
        t_obc[k:] = round(float(t_obc[k]), 2)
    # memoria: el registro crece 1,5 %/h; al llegar al 100 % se
    # bloquea, el perro guardián reinicia y el reinicio lo vacía
    mem = np.empty(n)
    uptime = np.empty(n)
    m, u = 20.0, 0.0
    ritmo = 1.5 if escenario == "memoria" else 0.0
    for i in range(n):
        crece = ritmo if t[i] >= t0 else 0.0
        m += crece * dt_s / 3600
        u += dt_s
        if m >= 100.0:
            m, u = 20.0, 0.0
        mem[i] = m + rng.normal(0, 0.05)
        uptime[i] = u
    return {"t_s": t, "sol": sol.astype(int), "v_bat": v,
            "i_bat": i_bat, "t_bat": t_bat, "t_obc": t_obc,
            "mem_pc": mem, "uptime_s": uptime}
