"""Estadística de pocas misiones: proporciones con su intervalo de Wilson."""
import math

Z95 = 1.959963984540054   # cuantil 0,975 de la normal estándar


def wilson(k: int, n: int, z: float = Z95) -> tuple[float, float]:
    """Intervalo de Wilson de una proporción: k éxitos en n ensayos.

    Mejor que p ± z·√(p(1−p)/n) con n pequeño o p cerca de 0 o de 1:
    nunca sale de [0, 1] y no se anula cuando k = 0 o k = n.
    """
    if n <= 0 or not 0 <= k <= n:
        raise ValueError("hace falta 0 ≤ k ≤ n y n > 0")
    p = k / n
    den = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    raiz = math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    mitad = z * raiz / den
    return max(0.0, centro - mitad), min(1.0, centro + mitad)


def wald(k: int, n: int, z: float = Z95) -> tuple[float, float]:
    """Intervalo «de manual» p ± z·√(p(1−p)/n), para comparar."""
    p = k / n
    m = z * math.sqrt(p * (1 - p) / n)
    return p - m, p + m
