# GPS NEO-6M: recorrido en tiempo real sobre un mapa

Un módulo **GPS NEO-6M**, un **Arduino Mega** como puente serie y un programa en **Python** que interpreta los mensajes NMEA y dibuja la posición, la velocidad y los satélites sobre un mapa.

Práctica de Tópicos de Sensores, Ingeniería Mecatrónica, IPN UPIIH. Hecha con Aldo Andrés Herrera de la Cruz.

## Cómo funciona

<p align="center">
  <img src="imagenes/recorrido_mapa.png" width="55%" alt="Recorrido en coche alrededor de la UPIIH coloreado por velocidad"/>
  <img src="imagenes/series_tiempo.png" width="38%" alt="Velocidad, altitud y satélites contra el tiempo"/>
</p>

Un Arduino Mega pasa los mensajes NMEA del NEO-6M a la computadora; un programa en Python los interpreta, convierte grados-minutos a grados decimales y dibuja la posición sobre un mapa junto con la velocidad, el rumbo, la altitud y los satélites. El recorrido en coche alrededor de la UPIIH y la Ciudad del Conocimiento quedó en `recorrido_gps.csv`: 983 puntos, 16 minutos y casi 5 km. Con más satélites a la vista el HDOP baja y la posición se estabiliza.

## Archivos

| Archivo | Qué es |
|---|---|
| [`gps_monitor_serial.ino`](gps_monitor_serial.ino) | Arduino Mega: pasa los mensajes del GPS a la computadora |
| [`gps_mapa.py`](gps_mapa.py) | Python: interpreta NMEA, dibuja el mapa en vivo y guarda el CSV |
| [`recorrido_gps.csv`](recorrido_gps.csv) | Recorrido registrado: fecha, hora, latitud, longitud, altitud, velocidad, rumbo, satélites y HDOP |

## Documentación

El [reporte técnico](Reporte_GPS_NEO6M.pdf) explica el principio del sensor, las conexiones, el código y las pruebas.

Más prácticas de sensores en mi perfil: [JosuePacheco05](https://github.com/JosuePacheco05).
