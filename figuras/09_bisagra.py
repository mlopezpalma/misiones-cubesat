"""Figura 9.2: panel desplegado del laboratorio. Izquierda, primera
frecuencia frente a la rigidez a giro de la bisagra (FEM de 16
elementos) con la asíntota del empotramiento. Derecha, los tres
primeros modos del voladizo empotrado."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

L = json.loads((REPO / "resultados/09_panel.json").read_text())
d = L["desplegado"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(estilo.ANCHO_IN, 2.3))
k = [float(x) for x in d["bisagra_hz"]]
f = list(d["bisagra_hz"].values())
a1.semilogx(k, f, "o-", color="0", ms=3.5)
a1.axhline(d["f_analitica_hz"][0], ls=":", color="0.4")
a1.text(k[0], d["f_analitica_hz"][0] * 0.93, "empotrado", fontsize=7,
        va="top")
a1.set_xlabel("Rigidez de la bisagra (N·m/rad)")
a1.set_ylabel("Primera frecuencia (Hz)")
a1.xaxis.set_major_formatter(plt.FuncFormatter(
    lambda v, _: f"{v:g}".replace(".", ",")))
x = [i / (len(d["modos"][0]) - 1) for i in range(len(d["modos"][0]))]
for m, est, nom in zip(d["modos"], ("-", "--", ":"),
                       ("1", "2", "3")):
    a2.plot(x, m, est, color="0", label=f"modo {nom}")
a2.axhline(0, color="0.7", lw=0.5)
a2.set_xlabel("Posición desde la bisagra, x/L")
a2.set_ylabel("Flecha (punta = 1)")
a2.legend(frameon=False, loc="upper left", fontsize=7, borderaxespad=0)
a2.set_yticks([-1, -0.5, 0, 0.5, 1])
a2.set_ylim(-1.05, 1.45)
a2.set_xticks([0, 0.25, 0.5, 0.75, 1])
estilo.coma(a2, "x", 2)
estilo.coma(a2, "y", 1)
fig.tight_layout(w_pad=1.5)
estilo.guardar(fig, "09-bisagra.png")
