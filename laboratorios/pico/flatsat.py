# FlatSat del capítulo 14 (MicroPython, Raspberry Pi Pico 2).
# Lee el magnetómetro LIS3MDL y el giróscopo del ICM-20948 por I2C
# a 10 Hz e imprime CSV por el USB: t_s, g(x,y,z) en °/s y
# m(x,y,z) en μT. Registros: hojas de datos ST DocID024204 Rev 6 y
# TDK DS-000189 v1.3. Copia este archivo a la placa como main.py.
from machine import I2C, Pin
import time

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400_000)
LIS, ICM = 0x1C, 0x69          # direcciones de las placas Adafruit


def esc(dir_, reg, val):
    i2c.writeto_mem(dir_, reg, bytes([val]))


def s16(lo, hi):
    v = lo | (hi << 8)
    return v - 65536 if v & 0x8000 else v


def iniciar():
    assert i2c.readfrom_mem(LIS, 0x0F, 1)[0] == 0x3D, "LIS3MDL"
    assert i2c.readfrom_mem(ICM, 0x00, 1)[0] == 0xEA, "ICM-20948"
    esc(LIS, 0x20, 0x70)   # CTRL_REG1: XY máximo rendimiento, 10 Hz
    esc(LIS, 0x21, 0x00)   # CTRL_REG2: ±4 gauss
    esc(LIS, 0x22, 0x00)   # CTRL_REG3: conversión continua
    esc(LIS, 0x23, 0x0C)   # CTRL_REG4: Z máximo rendimiento
    esc(ICM, 0x06, 0x01)   # PWR_MGMT_1: despierta, reloj automático
    time.sleep_ms(50)


def leer():
    m = i2c.readfrom_mem(LIS, 0x28 | 0x80, 6)   # MSB: autoincremento
    g = i2c.readfrom_mem(ICM, 0x33, 6)          # GYRO_XOUT_H…
    mag = [s16(m[i], m[i + 1]) / 6842 * 100 for i in (0, 2, 4)]
    gir = [s16(g[i + 1], g[i]) / 131 for i in (0, 2, 4)]
    return gir, mag                    # °/s (±250) y μT (±4 gauss)


iniciar()
t0 = time.ticks_ms()
print("t_s,gx,gy,gz,mx,my,mz")
while True:
    t = time.ticks_diff(time.ticks_ms(), t0) / 1000
    g, m = leer()
    print("%.3f,%.4f,%.4f,%.4f,%.3f,%.3f,%.3f" % ((t,) + tuple(g + m)))
    time.sleep_ms(100 - time.ticks_diff(time.ticks_ms(), t0) % 100)
