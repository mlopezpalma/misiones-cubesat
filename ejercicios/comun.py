"""Piezas comunes de los ejercicios paramétricos.

Cada capítulo tiene un módulo capNN.py con una lista EJERCICIOS de
funciones f(rng) -> (enunciado, solucion). El generador da a cada
estudiante un generador aleatorio propio, derivado de su identificador
(por ejemplo, su usuario de la universidad) con SHA-256: el mismo
identificador da siempre los mismos datos, y dos distintos, otros.
El identificador no se guarda en ningún archivo.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def rng_de(identificador: str, cap: str, ejercicio: str):
    """Generador reproducible para un estudiante, capítulo y ejercicio."""
    h = hashlib.sha256(f"{identificador}|{cap}|{ejercicio}".encode())
    return np.random.default_rng(int.from_bytes(h.digest()[:8], "big"))


def elegir(rng, valores):
    """Un elemento de una lista, con el generador del estudiante."""
    return valores[int(rng.integers(len(valores)))]


def redondo(rng, a, b, paso):
    """Un número entre a y b múltiplo de paso (datos limpios)."""
    n = int(round((b - a) / paso))
    return round(a + paso * int(rng.integers(n + 1)), 10)
