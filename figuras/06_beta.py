"""Figura 6.2: ángulo beta y fracción de la órbita en eclipse durante
2027 para tres órbitas supuestas: heliosíncrona de 500 km con el nodo
ascendente a las 10:30 y a las 06:00, y una órbita de 51,6° y 420 km
como la de la Estación Espacial Internacional (nodo inicial arbitrario)."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "calculos"))
from figuras import estilo  # noqa: E402
from misiones import geometria as G  # noqa: E402
import cap06  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

ann = cap06.orbitas_anuales()
etiquetas = {"sso1030": ("SSO 500 km, LTAN 10:30", "0.0", "-"),
             "sso0600": ("SSO 500 km, LTAN 06:00", "0.35", "--"),
             "iss": ("51,6°, 420 km", "0.55", ":")}
fig, (a1, a2) = plt.subplots(2, 1, figsize=(estilo.ANCHO_IN, 3.9),
                             sharex=True)
for k, (h, b) in ann.items():
    nom, c, ls = etiquetas[k]
    d = range(len(b))
    a1.plot(d, b, color=c, ls=ls, label=nom)
    a2.plot(d, [100 * G.fraccion_eclipse(h, x) for x in b], color=c, ls=ls)
for s in (1, -1):
    a1.axhline(s * G.beta_critico(500), color="0.8", lw=0.6)
a1.set_ylabel("Ángulo beta (°)")
a1.legend(frameon=False, loc="upper center", ncol=3,
           bbox_to_anchor=(0.5, -0.08), fontsize=7)
a2.set_ylabel("Órbita en sombra (%)")
a2.set_xlabel("Día de 2027")
a1.set_title("Ángulo beta (líneas grises: ±β* a 500 km)")
fig.tight_layout()
estilo.guardar(fig, "06-beta.png")
