# GPS NEO-6M: recorrido en tiempo real sobre un mapa

Un Arduino Mega pasa los mensajes NMEA del GPS NEO-6M a la computadora, y un programa de Python los interpreta, dibuja la posición sobre una imagen del mapa y guarda el recorrido en CSV.

Práctica de Tópicos de Sensores, Ingeniería Mecatrónica, IPN UPIIH. Hecha con Aldo Andrés Herrera de la Cruz.

<p align="center">
  <img src="imagenes/recorrido_mapa.png" width="55%" alt="Recorrido en coche alrededor de la UPIIH coloreado por velocidad"/>
  <img src="imagenes/series_tiempo.png" width="38%" alt="Velocidad, altitud y satélites contra el tiempo"/>
</p>

## Requisitos

**Hardware**

- Arduino Mega (se usa su segundo puerto serie, `Serial1`)
- Módulo GPS NEO-6M con su antena, de preferencia con vista al cielo

**Software**

- Arduino IDE
- Python 3 con `pyserial`, `numpy`, `matplotlib` y `pillow`:
  ```
  pip install pyserial numpy matplotlib pillow
  ```
- Una captura del mapa de la zona guardada como **`mapa.png`** junto a `gps_mapa.py` (no viene en el repo)

## Conexiones

| NEO-6M | Arduino Mega |
|---|---|
| VCC | 5 V |
| GND | GND |
| TX | RX1, pin 19 |
| RX | TX1, pin 18 |

El GPS va a 9600 baudios y el Mega lo reenvía a la computadora a 115200.

## Cómo correrlo

1. Sube `gps_monitor_serial.ino` al Mega. En el monitor serie a 115200 deben verse líneas que empiezan con `$GP...`.
2. Cierra el monitor serie y, en `gps_mapa.py`, cambia `PUERTO` al puerto del Mega (`COM3` en mi computadora).
3. Calibra el mapa con dos puntos que se vean en `mapa.png`, lo más separados posible:
   - corre el programa y da clic sobre cada punto: en la consola sale su pixel;
   - en Google Maps, clic derecho sobre ese mismo lugar para copiar su latitud y longitud;
   - escribe los dos en `P1` y `P2`.
4. Corre:
   ```
   python gps_mapa.py
   ```
   La ventana muestra el punto y el recorrido sobre el mapa, una brújula con el rumbo y los datos: latitud, longitud, altitud, velocidad, satélites, HDOP, fecha y hora.

Cada vez que se corre, el programa **reescribe** `recorrido_gps.csv`. Si quieres conservar el recorrido de este repo, cópialo antes.

## Qué guarda

`recorrido_gps.csv`, una fila por cada mensaje con posición válida:

```
Fecha,Hora,Latitud,Longitud,Altitud_m,Velocidad_kmh,Rumbo_grados,Satelites,HDOP
12/11/2026,12:26:54,20.112715,-98.845082,,1.05,,5,2.56
```

El recorrido que viene en el repo es una vuelta en coche alrededor de la UPIIH y la Ciudad del Conocimiento: 983 puntos, 16 minutos y casi 5 km.

## Configuración

| Variable | Para qué |
|---|---|
| `PUERTO`, `BAUDIOS` | Puerto del Mega y velocidad (115200) |
| `IMAGEN_MAPA` | Nombre de la imagen del mapa |
| `ZONA_HORARIA` | Horas respecto a UTC (−6 en Hidalgo) |
| `VEL_MIN_RUMBO` | Debajo de esta velocidad (km/h) no se muestra el rumbo, porque brinca |
| `P1`, `P2` | Los dos puntos de calibración: pixel, latitud y longitud |

## Si algo no funciona

- **"No llegan datos":** revisa que TX del GPS vaya a RX1 del Mega y que el monitor serie esté cerrado.
- **"Buscando satélites...":** el NEO-6M tarda unos minutos en el primer arranque y casi no funciona bajo techo.
- **"¡fuera del mapa!":** la calibración de `P1` y `P2` no corresponde a la imagen.

## Estructura

```
gps_monitor_serial.ino    Arduino Mega: puente entre el GPS y la computadora
gps_mapa.py               interpreta NMEA (RMC y GGA), mapa en vivo y CSV
recorrido_gps.csv         recorrido registrado en la práctica
imagenes/                 mapa del recorrido y gráficas
Reporte_GPS_NEO6M.pdf
```

## Documentación

El [reporte técnico](Reporte_GPS_NEO6M.pdf) explica cómo funciona el GPS, el formato NMEA, la conversión a grados decimales y el análisis del recorrido.
