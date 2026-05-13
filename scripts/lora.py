# lora.py
import serial
import time
import os
from datetime import datetime

# Configuració
PORT_RF = "/dev/ttyUSB0"
BAUDRATE = 9600

LOG_PATH_MAIN = "/data/cubesat_bosco/logs/maindata.log"
LOG_PATH_GPS = "/data/cubesat_bosco/logs/gps_data.log"
LOG_PATH_TX = "/data/cubesat_bosco/logs/rf_transmissions.log"

ID_MISSIO = "[BOSCO-3.0]"  # Capçalera de la missió

def llegir_ultima_linia(ruta_fitxer):
    if not os.path.exists(ruta_fitxer):
        return None
    with open(ruta_fitxer, "r") as f:
        linies = f.readlines()
        if linies:
            return linies[-1].strip()
        else:
            return None

def gps_valid(gps_line):
    """Considerem vàlid si té coordenades recognoscibles."""
    return gps_line and "N" in gps_line and "E" in gps_line

def iniciar_rf():
    try:
        rf_serial = serial.Serial(PORT_RF, BAUDRATE, timeout=1)
        print(f"[RF] Connectat a {PORT_RF} a {BAUDRATE} bps.")
        return rf_serial
    except serial.SerialException as e:
        print(f"[ERROR] No es pot obrir el port {PORT_RF}: {e}")
        return None

def escriure_log_tx(missatge):
    try:
        with open(LOG_PATH_TX, "a") as f:
            f.write(missatge + "\n")
    except Exception as e:
        print(f"[LOG] Error escrivint a {LOG_PATH_TX}: {e}")

def enviar_dades(rf_serial):
    while True:
        try:
            main_data = llegir_ultima_linia(LOG_PATH_MAIN)
            gps_data = llegir_ultima_linia(LOG_PATH_GPS)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            if not main_data:
                print("[AVÍS] No s’ha trobat dades del main.log, s’omet l’enviament.")
                time.sleep(10)
                continue

            if gps_valid(gps_data):
                missatge = f"{ID_MISSIO}|{timestamp},{main_data} | {gps_data}"
            else:
                missatge = f"{ID_MISSIO}|{timestamp},{main_data}"

            rf_serial.write((missatge + "\n").encode('utf-8'))
            escriure_log_tx(missatge)
            print(f"[RF-TX] Enviat: {missatge}")
            time.sleep(10)

        except KeyboardInterrupt:
            print("\n[RF] Finalitzat per l’usuari.")
            break

if __name__ == "__main__":
    rf_serial = iniciar_rf()
    if rf_serial:
        enviar_dades(rf_serial)
