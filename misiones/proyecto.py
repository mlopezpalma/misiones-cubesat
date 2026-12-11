"""Gestión del proyecto: cronograma (camino crítico y Monte Carlo),
valor ganado, riesgos, FMECA y permanencia del equipo.

Unidades: semanas y euros salvo que el nombre diga otra cosa.

Fuentes (investigacion/fuentes-verificadas.md):
- Cronograma, costes y riesgos: ECSS-M-ST-60C (cost and schedule
  management, 31 jul 2008) y ECSS-M-ST-80C (risk management, 31 jul
  2008); las escalas de la matriz de riesgos son las del libro.
- FMECA: ECSS-Q-ST-30-02C (6 mar 2009, reconfirmada en 2023): CN =
  SN · PN; gravedad catastrófica 4, crítica 3, mayor 2, menor 1;
  probabilidad (ejemplo de la norma, adaptable) probable > 10⁻¹ → 4,
  ocasional 10⁻³–10⁻¹ → 3, remota 10⁻⁵–10⁻³ → 2, extremadamente
  remota ≤ 10⁻⁵ → 1; elemento crítico si es catastrófico o CN ≥ 6.
  Tablas leídas en una copia de lectura de la norma [S].
- Distribución triangular y PERT: cualquier texto de gestión de
  proyectos; Monte Carlo con semilla fija.
"""
import numpy as np

# ------------------------------------------------ cronograma
def cpm(tareas, dur):
    """Camino crítico. tareas: {id: [predecesoras]} en orden
    topológico; dur: {id: duración}. Devuelve (fin, inicio_temprano,
    holgura) con holgura = inicio tardío − inicio temprano."""
    ini, fin = {}, {}
    for t, pre in tareas.items():
        ini[t] = max((fin[p] for p in pre), default=0.0)
        fin[t] = ini[t] + dur[t]
    total = max(fin.values())
    suc = {t: [s for s, pre in tareas.items() if t in pre]
           for t in tareas}
    tarde = {}
    for t in reversed(list(tareas)):
        f_tarde = min((tarde[s] for s in suc[t]), default=total)
        tarde[t] = f_tarde - dur[t]
    holgura = {t: tarde[t] - ini[t] for t in tareas}
    return total, ini, holgura


def triangular(rng, est, n):
    """n muestras de una triangular (optimista, probable, pesimista)."""
    a, m, b = est
    if a == b:                       # duración sin incertidumbre
        return np.full(n, float(a))
    return rng.triangular(a, m, b, n)


def media_pert(est):
    """Media de la estimación de tres puntos de PERT: (a + 4m + b)/6."""
    a, m, b = est
    return (a + 4 * m + b) / 6


def montecarlo(tareas, estimas, n, rng):
    """Duración total en n proyectos simulados y fracción de veces que
    cada tarea está en el camino crítico (índice de criticidad)."""
    muestras = {t: triangular(rng, estimas[t], n) for t in tareas}
    ini, fin = {}, {}
    for t, pre in tareas.items():
        ini[t] = (np.max([fin[p] for p in pre], axis=0) if pre
                  else np.zeros(n))
        fin[t] = ini[t] + muestras[t]
    total = np.max([fin[t] for t in tareas], axis=0)
    # camino crítico hacia atrás: la tarea que termina la última y,
    # desde ella, la predecesora que la retrasa
    critica = {t: np.zeros(n, bool) for t in tareas}
    ultima = np.array(list(tareas))[np.argmax(
        [fin[t] for t in tareas], axis=0)]
    for k in range(n):
        t = ultima[k]
        while True:
            critica[t][k] = True
            pre = tareas[t]
            if not pre:
                break
            t = max(pre, key=lambda p: fin[p][k])
    indice = {t: float(critica[t].mean()) for t in tareas}
    return total, indice


def percentil(x, p):
    return float(np.percentile(x, p))


# ------------------------------------------------ valor ganado
def valor_ganado(pv, ev, ac, bac):
    """Índices del valor ganado: SPI = EV/PV, CPI = EV/AC, desviaciones
    y estimación al terminar EAC = BAC/CPI (si el rendimiento sigue)."""
    cpi = ev / ac
    return {"sv": ev - pv, "cv": ev - ac, "spi": ev / pv, "cpi": cpi,
            "eac": bac / cpi, "vac": bac - bac / cpi}


# ------------------------------------------------ riesgos y FMECA
def exposicion(prob, impacto):
    """Índice de riesgo del libro: probabilidad · impacto (1–5)."""
    return prob * impacto


def nivel_riesgo(indice):
    """Semáforo del libro: < 6 bajo, 6–12 medio, ≥ 15 alto."""
    if indice >= 15:
        return "alto"
    return "medio" if indice >= 6 else "bajo"


def numero_probabilidad(p):
    """PN de la ECSS-Q-ST-30-02C (escala de ejemplo de la norma)."""
    if p > 1e-1:
        return 4
    if p > 1e-3:
        return 3
    if p > 1e-5:
        return 2
    return 1


GRAVEDAD = {"catastrófica": 4, "crítica": 3, "mayor": 2, "menor": 1}


def criticidad(gravedad, p):
    """CN = SN · PN y si el modo de fallo hace crítico al elemento."""
    sn = GRAVEDAD[gravedad]
    cn = sn * numero_probabilidad(p)
    return cn, (sn == 4 or cn >= 6)


# ------------------------------------------------ el equipo
def permanencia(q_semestre, semestres):
    """Fracción esperada del equipo inicial que sigue tras n semestres
    si cada persona se va con probabilidad q cada semestre."""
    return (1 - q_semestre) ** semestres


def fiabilidad_serie(rs):
    """Fiabilidad de subsistemas independientes en serie: ∏ Rᵢ."""
    return float(np.prod(rs))
