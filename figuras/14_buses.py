"""Figura 14: tiempo para leer 12 bytes de un sensor con cada bus,
según el modelo de bits de misiones.computador."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from figuras import estilo  # noqa: E402
from misiones import computador as C  # noqa: E402

estilo.aplicar()
import matplotlib.pyplot as plt  # noqa: E402

casos = [("UART\n115,2 kbaud", C.uart_tiempo(13, 115200)),
         ("I2C\n100 kHz", C.i2c_tiempo(12, 100e3)),
         ("I2C\n400 kHz", C.i2c_tiempo(12, 400e3)),
         ("CAN\n500 kbit/s", 2 * C.can_tiempo(6, 500e3)),
         ("I2C\n1 MHz", C.i2c_tiempo(12, 1e6)),
         ("CAN\n1 Mbit/s", 2 * C.can_tiempo(6, 1e6)),
         ("SPI\n10 MHz", C.spi_tiempo(12, 10e6))]
fig, ax = plt.subplots(figsize=(estilo.ANCHO_IN, 2.4))
ax.bar(range(len(casos)), [t * 1e6 for _, t in casos], color="0.6",
       ec="0", lw=0.5)
ax.set_xticks(range(len(casos)), [n for n, _ in casos], fontsize=7)
ax.set_yscale("log")
ax.set_ylabel("Tiempo (μs)")
for i, (_, t) in enumerate(casos):
    ax.text(i, t * 1e6 * 1.15, f"{t * 1e6:.0f}".replace(".", ","),
            ha="center", fontsize=7)
ax.set_ylim(5, 4000)
fig.tight_layout()
estilo.guardar(fig, "14-buses.png")
