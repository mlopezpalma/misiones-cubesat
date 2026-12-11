"""Estilo común de las figuras: grises, 300 ppp, letra ≥ 7 pt."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ANCHO_IN = 4.7
GRISES = ["0.0", "0.35", "0.6", "0.8"]


def aplicar():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8,
        "axes.titlesize": 8.5, "axes.labelsize": 8,
        "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
        "legend.fontsize": 7.5, "axes.linewidth": 0.6,
        "lines.linewidth": 1.0, "savefig.dpi": 300,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.formatter.use_locale": False,
    })


def coma(ax, eje="y", dec=None):
    """Coma decimal en las marcas de un eje."""
    from matplotlib.ticker import FuncFormatter

    def f(v, _):
        t = f"{v:.{dec}f}" if dec is not None else f"{v:g}"
        return t.replace(".", ",").replace("-", "−")
    (ax.yaxis if eje == "y" else ax.xaxis).set_major_formatter(
        FuncFormatter(f))


def guardar(fig, nombre):
    from pathlib import Path
    ruta = Path(__file__).resolve().parent / "png" / nombre
    fig.savefig(ruta, dpi=300, bbox_inches="tight", facecolor="white")
    print(ruta.name)
