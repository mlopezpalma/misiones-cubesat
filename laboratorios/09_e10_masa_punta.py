"""Ejercicio 9.10: el panel desplegado del laboratorio 9 con una masa
de 15 g en la punta (un magnetómetro), con FEM y con Rayleigh."""
import importlib
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from misiones import estructura as E  # noqa: E402

lab = importlib.import_module("09_panel")
MP = 0.015                                   # kg en la punta
m_lin, ei, _ = lab.propiedades()
for n in (1, 2, 4, 16):
    f = E.fem_voladizo(lab.L, ei, m_lin, n, m_punta=MP)[0]
    print(f"FEM {n:2d} elementos: {f:.3f} Hz")
k = 3 * ei / lab.L ** 3                      # rigidez en la punta
m_ef = MP + 33 / 140 * m_lin * lab.L         # Rayleigh
print(f"Rayleigh: {math.sqrt(k / m_ef) / (2 * math.pi):.3f} Hz")
