# gps.py
import serial
import pynmea2
import time

GPS_PORT = "/dev/ttyUSB1"
BAUDRATE = 9600
LOG_PATH = "/data/cubesat_bosco/logs/gps_data.log"

def iniciar_connexio_gps():
    try:
        gps_serial = serial.Serial(GPS_PORT, BAUDRATE, timeout=1)
        print(f"[GPS] Connectat correctament a {GPS_PORT} a {BAUDRATE} bps.")
        return gps_serial
    except serial.SerialException as e:
        print(f"[ERROR] No es pot obrir el port {GPS_PORT}: {e}")
        return None

def llegir_dades(gps_serial):
    lat = lon = alt = vel = angle = None

    while True:
        try:
            linia = gps_serial.readline().decode('utf-8', errors='ignore').strip()

            if linia.startswith('$GPRMC'):
                msg = pynmea2.parse(linia)
                if msg.status == 'A':
                    lat = round(msg.latitude, 6)
                    lon = round(msg.longitude, 6)
                    vel = round(float(msg.spd_over_grnd) * 1.852, 2)  # Convertim nusos a km/h
                    angle = round(float(msg.true_course), 1) if msg.true_course else 0.0

            elif linia.startswith('$GPGGA'):
                msg = pynmea2.parse(linia)
                if msg.gps_qual and int(msg.gps_qual) > 0:
                    alt = round(float(msg.altitude), 1)

            if None not in (lat, lon, alt, vel, angle):
                timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                linia_log = (
                    f"{timestamp}, {lat:.6f} N, {lon:.6f} E, "
                    f"{alt:.1f} M, {vel:.2f} km/h, {angle:.1f}°"
                )
                print(f"[GPS] {linia_log}")

                with open(LOG_PATH, "a") as f:
                    f.write(linia_log + "\n")

                # Neteja per evitar duplicats
                lat = lon = alt = vel = angle = None
                time.sleep(10)

        except pynmea2.ParseError:
            continue
        except KeyboardInterrupt:
            print("\n[GPS] Finalitzat per l’usuari.")
            break

if __name__ == "__main__":
    gps_serial = iniciar_connexio_gps()
    if gps_serial:
        llegir_dades(gps_serial)
