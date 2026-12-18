import serial
import csv
import time
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from PIL import Image

# ===================== CONFIGURA AQUÍ =====================
PUERTO = "COM3"          # Arduino (USB-SERIAL CH340)
BAUDIOS = 115200
IMAGEN_MAPA = "mapa.png"
ZONA_HORARIA = -6        # Hidalgo: UTC-6 todo el año
VEL_MIN_RUMBO = 5.0      # km/h, tu nota: abajo de esto el rumbo no sirve

# Calibración: dos puntos visibles en la imagen, lo más separados posible.
# "px": pixel en la imagen (da clic en el mapa y se imprime en la consola)
# lat/lon: clic derecho en Google Maps sobre ese mismo punto
# P1: promedio de 37 lecturas del GPS parados en la glorieta (11/11/2026)
# P2: calculado con la escala de Google Maps zoom 17 (1.12 m por pixel); se puede afinar con clic derecho en Google Maps
P1 = {"px": (287, 608),  "lat": 20.111682, "lon": -98.843067}  # glorieta Ciudad del Conocimiento
P2 = {"px": (1428, 325), "lat": 20.114828, "lon": -98.830776}  # glorieta de la derecha

DIRECCIONES = ["N", "NE", "E", "SE", "S", "SO", "O", "NO"]

dato = {"lat": None, "lon": None, "alt": None, "sats": None, "hdop": None,
        "vel": None, "rumbo": None, "fecha": None, "fix": False}
recorrido_x, recorrido_y = [], []
ultima_linea = 0.0

archivo = open("recorrido_gps.csv", "w", newline="", encoding="utf-8")
csvout = csv.writer(archivo)
csvout.writerow(["Fecha", "Hora", "Latitud", "Longitud", "Altitud_m",
                 "Velocidad_kmh", "Rumbo_grados", "Satelites", "HDOP"])

gps = serial.Serial(PUERTO, BAUDIOS, timeout=0.2)
time.sleep(2)  # El Mega se reinicia al abrir el puerto


def a_decimal(valor, hemisferio):
    if not valor:
        return None
    valor = float(valor)
    grados = int(valor // 100)
    minutos = valor - grados * 100
    decimal = grados + minutos / 60
    return -decimal if hemisferio in ("S", "W") else decimal


def numero(texto):
    try:
        return float(texto)
    except ValueError:
        return None


def latlon_a_pixel(lat, lon):
    (x1, y1), (x2, y2) = P1["px"], P2["px"]
    x = x1 + (lon - P1["lon"]) * (x2 - x1) / (P2["lon"] - P1["lon"])
    y = y1 + (lat - P1["lat"]) * (y2 - y1) / (P2["lat"] - P1["lat"])
    return x, y


def procesar(linea):
    campos = linea.split("*")[0].split(",")   # quita el checksum
    tipo = campos[0]

    # RMC: posición, velocidad, rumbo, fecha y hora
    if tipo.endswith("RMC") and len(campos) >= 10:
        if campos[2] != "A":
            dato["fix"] = False
            return
        lat = a_decimal(campos[3], campos[4])
        lon = a_decimal(campos[5], campos[6])
        if lat is None or lon is None:
            return

        nudos = numero(campos[7])
        dato.update(lat=lat, lon=lon, fix=True,
                    vel=nudos * 1.852 if nudos is not None else None,
                    rumbo=numero(campos[8]))
        try:
            utc = datetime.strptime(campos[9] + campos[1][:6], "%d%m%y%H%M%S")
            dato["fecha"] = utc + timedelta(hours=ZONA_HORARIA)
        except ValueError:
            pass

        x, y = latlon_a_pixel(lat, lon)
        recorrido_x.append(x)
        recorrido_y.append(y)
        guardar()

    # GGA: altitud, satélites y precisión
    elif tipo.endswith("GGA") and len(campos) >= 10:
        if campos[7].isdigit():
            dato["sats"] = int(campos[7])
        dato["hdop"] = numero(campos[8])
        dato["alt"] = numero(campos[9])


def guardar():
    f = dato["fecha"]
    csvout.writerow([
        f.strftime("%d/%m/%Y") if f else "", f.strftime("%H:%M:%S") if f else "",
        dato["lat"], dato["lon"], dato["alt"], dato["vel"],
        dato["rumbo"], dato["sats"], dato["hdop"]])
    archivo.flush()


def texto_o_guion(valor, formato):
    return format(valor, formato) if valor is not None else "--"


# ------------------------- Ventana -------------------------
# Image.open detecta el formato real (PNG, JPG...) aunque la extensión no coincida
mapa = np.asarray(Image.open(Path(__file__).parent / IMAGEN_MAPA).convert("RGB"))
alto, ancho = mapa.shape[:2]

fig = plt.figure("GPS NEO-6M - Mapa en vivo", figsize=(14, 6.5))

ax_mapa = fig.add_axes([0.01, 0.03, 0.70, 0.90])
ax_mapa.imshow(mapa)
ax_mapa.set_xlim(0, ancho)
ax_mapa.set_ylim(alto, 0)
ax_mapa.set_axis_off()
titulo = ax_mapa.set_title("Conectando...", fontsize=11)
linea_rec, = ax_mapa.plot([], [], "-", color="royalblue", lw=2.5, alpha=0.8)
punto, = ax_mapa.plot([], [], "o", color="red", ms=14, mec="white", mew=2.5, zorder=5)
etiqueta = ax_mapa.text(0, 0, "", fontsize=9, color="darkred", fontweight="bold",
                        bbox=dict(fc="white", ec="darkred", alpha=0.85),
                        zorder=6, visible=False)

ax_bru = fig.add_axes([0.75, 0.50, 0.22, 0.42], projection="polar")
ax_bru.set_theta_zero_location("N")
ax_bru.set_theta_direction(-1)
ax_bru.set_xticks(np.radians(range(0, 360, 45)))
ax_bru.set_xticklabels(DIRECCIONES)
ax_bru.set_yticks([])
ax_bru.set_ylim(0, 1)
ax_bru.set_title("Rumbo", pad=12)
aguja = ax_bru.annotate("", xy=(0, 0.85), xytext=(0, 0),
                        arrowprops=dict(arrowstyle="-|>", color="red",
                                        lw=3, mutation_scale=25))
aguja.set_visible(False)

ax_txt = fig.add_axes([0.73, 0.03, 0.26, 0.42])
ax_txt.set_axis_off()
texto = ax_txt.text(0, 1, "", va="top", family="monospace", fontsize=11)


def actualizar(frame):
    global ultima_linea

    # Leer las líneas disponibles (igual que en tu práctica)
    while gps.in_waiting:
        linea = gps.readline().decode("ascii", errors="ignore").strip()
        if linea.startswith("$"):
            ultima_linea = time.time()
            try:
                procesar(linea)
            except (ValueError, IndexError):
                pass

    # Estado
    if time.time() - ultima_linea > 3:
        titulo.set_text("No llegan datos: revisa el puerto y los cables del GPS")
    elif not dato["fix"]:
        titulo.set_text(f"Buscando satélites... ({dato['sats'] or 0} a la vista)")
    else:
        titulo.set_text(f"Señal GPS OK - {dato['sats']} satélites")

    if dato["lat"] is None:
        texto.set_text("Esperando posición válida...")
        return

    # Punto y recorrido en el mapa
    x, y = latlon_a_pixel(dato["lat"], dato["lon"])
    punto.set_data([x], [y])
    linea_rec.set_data(recorrido_x, recorrido_y)
    etiqueta.set_position((x + 15, y - 15))
    etiqueta.set_text(f"{dato['lat']:.6f}, {dato['lon']:.6f}")
    etiqueta.set_visible(True)
    if not (0 <= x <= ancho and 0 <= y <= alto):
        titulo.set_text(titulo.get_text() + "  — ¡fuera del mapa! revisa la calibración")

    # Brújula
    vel, rumbo = dato["vel"], dato["rumbo"]
    if vel is not None and rumbo is not None and vel >= VEL_MIN_RUMBO:
        aguja.xy = (np.radians(rumbo), 0.85)
        aguja.set_visible(True)
        txt_rumbo = f"{rumbo:.0f}° ({DIRECCIONES[round(rumbo / 45) % 8]})"
    else:
        aguja.set_visible(False)
        txt_rumbo = f"-- (< {VEL_MIN_RUMBO:.0f} km/h)"

    f = dato["fecha"]
    texto.set_text(
        f"Latitud:   {dato['lat']:.6f}°\n"
        f"Longitud:  {dato['lon']:.6f}°\n"
        f"Altitud:   {texto_o_guion(dato['alt'], '.1f')} m\n"
        f"Velocidad: {texto_o_guion(vel, '.1f')} km/h\n"
        f"Rumbo:     {txt_rumbo}\n"
        f"Satélites: {texto_o_guion(dato['sats'], 'd')}\n"
        f"HDOP:      {texto_o_guion(dato['hdop'], '.1f')} (menor = mejor)\n"
        f"Fecha:     {f.strftime('%d/%m/%Y') if f else '--'}\n"
        f"Hora:      {f.strftime('%H:%M:%S') if f else '--'}"
    )


def al_dar_clic(evento):
    if evento.inaxes == ax_mapa:
        print(f"Pixel: x={evento.xdata:.0f}, y={evento.ydata:.0f}")


fig.canvas.mpl_connect("button_press_event", al_dar_clic)
ani = FuncAnimation(fig, actualizar, interval=500, cache_frame_data=False)

try:
    plt.show()
finally:
    gps.close()
    archivo.close()