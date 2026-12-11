# Laboratorios

## Capítulo 1: base de datos de nanosatélites

`01_base_datos.py` lee un CSV con las columnas `id, anio, formato, organizacion, estado, subsistema` y calcula la tasa de éxito en órbita por año y por organización, con su intervalo de Wilson, y el Pareto de los subsistemas que fallaron.

- **Sin argumentos** usa `datos/ejemplo_misiones.csv`, que es **sintético** (lo genera `datos/generar_ejemplo.py`): sirve para probar el programa, no para sacar conclusiones sobre misiones reales.
- **Con datos reales**, construye tú el CSV a partir de una fuente pública y cita su licencia y la fecha de consulta (fuentes comprobadas el 2026-12-10):
  - SatNOGS DB (db.satnogs.org, Libre Space Foundation): datos públicos con licencia CC BY-SA 4.0 y API; tiene el estado de cada satélite (vivo, muerto, reentrado), no la causa del fallo.
  - Nanosats Database (nanosats.eu, Erik Kulu): permite usar sus figuras citando la fuente, pero no ofrece descarga de los datos; las cifras se copian a mano de sus tablas y figuras.
  - Los artículos de M. Swartwout (por ejemplo, *Journal of Small Satellites*, 2013) dan tasas agregadas; su lista ya no se publica.
- Las descargas van a `~/.cache/libro020/`, nunca dentro del repositorio.

## Capítulo 14: el FlatSat

`14_flatsat.py` analiza una grabación CSV con las columnas `t_s, gx, gy, gz, mx, my, mz` (°/s y μT), como la que imprime `pico/flatsat.py` en una Raspberry Pi Pico 2 con un LIS3MDL y un ICM-20948 por I2C.

- **Sin argumentos** usa `datos/flatsat_sintetico.csv`, **sintético** (lo genera `datos/generar_flatsat.py` con semilla 2026 y los ruidos de las hojas de datos): no es una medida real.
- **Con tu grabación**: `14_flatsat.py mi_flatsat.csv 300`, donde 300 es la duración en segundos de la fase con la placa quieta.
