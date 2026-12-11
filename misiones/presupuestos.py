"""Presupuestos de una misión CubeSat con sus márgenes: masa, potencia
y energía, datos, enlace, memoria y vida orbital. Lo usa el proyecto
integrador (capítulo 23); reutiliza cubesat, geometria, operaciones y
atmosfera sin cambiarlos.

Unidades: kg, W, Wh, s, dB, Hz y K salvo que el nombre diga otra cosa.

Fuentes (investigacion/fuentes-verificadas.md):
- Política de márgenes: ESA, «System Margin Policy for ESA IOD CubeSat
  Projects», TEC-SY/77/2016/POL/RW, Issue 1 Rev 0 (18 feb 2016):
  margen de sistema del 20 % en masa y potencia en la PDR; margen de
  madurez de cada equipo del 5 % (existente), 10 % (con cambios
  menores) o 20 % (nuevo o con cambios mayores); memoria con un
  margen de al menos el 50 % y procesador con un pico ≤ 50 %.
- Balance de enlace: ecuación de Friis y ruido térmico kTB, con
  k = 1,380649·10⁻²³ J/K (SI, valor exacto desde 2019).
"""
from misiones.enlace import C_LUZ  # noqa: F401
from misiones.enlace import K_B as K_BOLTZMANN  # noqa: F401
from misiones.enlace import db, perdida_espacio_libre  # noqa: F401

MADUREZ = {"existente": 0.05, "cambios menores": 0.10, "nuevo": 0.20}
MARGEN_SISTEMA = 0.20


# ------------------------------------------------ masa y potencia
def con_madurez(items):
    """Suma de valores nominales y con margen de madurez.

    items: lista de (nombre, valor, madurez). Devuelve (nominal,
    con_madurez)."""
    nom = sum(v for _, v, _ in items)
    mad = sum(v * (1 + MADUREZ[m]) for _, v, m in items)
    return nom, mad


def margen_disponible(limite, valor):
    """Margen disponible respecto al valor: (límite − valor)/valor."""
    return (limite - valor) / valor


def potencia_media(cargas):
    """Potencia media (W) de cargas (nombre, W, ciclo, madurez):
    nominal y con madurez."""
    items = [(n, w * c, m) for n, w, c, m in cargas]
    return con_madurez(items)


def generacion_media(p_sol_w, f_eclipse):
    """Potencia media en la órbita de unos paneles que dan p_sol_w al
    sol: p_sol·(1 − f_eclipse)."""
    return p_sol_w * (1 - f_eclipse)


def profundidad_descarga(p_carga_w, t_eclipse_s, capacidad_wh,
                         rend_descarga=0.95):
    """Fracción de la batería que se gasta en un eclipse."""
    return p_carga_w * t_eclipse_s / 3600 / rend_descarga / capacidad_wh


def estado_carga(p_gen_sol, p_carga, periodo_s, f_eclipse, cap_wh,
                 orbitas=3, dt=10.0, soc0=1.0, rend_carga=0.9,
                 rend_descarga=0.95):
    """Estado de carga de la batería órbita a órbita, con el eclipse al
    final de cada órbita. Devuelve (t_s, soc)."""
    n = int(orbitas * periodo_s / dt)
    t, soc, s = [], [], soc0
    for i in range(n):
        ti = i * dt
        sol = (ti % periodo_s) < (1 - f_eclipse) * periodo_s
        p = (p_gen_sol if sol else 0.0) - p_carga
        p = p * rend_carga if p > 0 else p / rend_descarga
        s = min(1.0, max(0.0, s + p * dt / 3600 / cap_wh))
        t.append(ti)
        soc.append(s)
    return t, soc


# ------------------------------------------------ enlace
def enlace(p_tx_w, g_tx_db, g_rx_db, d_km, f_hz, t_sis_k, tasa_bps,
           perdidas_db, eb_n0_req_db):
    """Balance de enlace: PIRE, pérdida de espacio libre, Eb/N0 recibida
    y margen sobre la necesaria (todo en dB)."""
    pire = db(p_tx_w) + g_tx_db
    lfs = perdida_espacio_libre(d_km, f_hz)
    c = pire - lfs - perdidas_db + g_rx_db              # dBW
    n0 = db(K_BOLTZMANN * t_sis_k)                       # dBW/Hz
    eb_n0 = c - n0 - db(tasa_bps)
    return {"pire_dbw": pire, "lfs_db": lfs, "c_dbw": c,
            "n0_dbw_hz": n0, "eb_n0_db": eb_n0,
            "margen_db": eb_n0 - eb_n0_req_db}


# ------------------------------------------------ el veredicto
def semaforo(margen, requerido):
    """«cumple» si el margen alcanza el requerido, «justo» si es
    positivo pero menor, «no cumple» si es negativo."""
    if margen >= requerido:
        return "cumple"
    return "justo" if margen >= 0 else "no cumple"
