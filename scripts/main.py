# /data/cubesat_bosco/scripts/main.py

from sense_hat import SenseHat
from time import sleep, strftime
import os
import csv
import traceback
import signal
import sys
from voice_led import say

sense = SenseHat()
sense.set_rotation(270)

# 📂 Directori base
base_dir = "/data/cubesat_bosco"
log_dir = os.path.join(base_dir, "logs")
os.makedirs(log_dir, exist_ok=True)

data_file = os.path.join(log_dir, "maindata.log")
error_file = os.path.join(log_dir, "errors.log")

# ✅ Si el fitxer de dades no existeix, escrivim capçaleres
if not os.path.exists(data_file):
    with open(data_file, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([
            "timestamp",
            "temp_C", "humidity_%", "pressure_hPa",
            "acc_x", "acc_y", "acc_z",
            "gyro_x", "gyro_y", "gyro_z",
            "mag_x", "mag_y", "mag_z"
        ])

# 🟢 Missatge d'inici
#say("All sensors are now collecting data")

# 🔴 Missatge al sortir
def exit_handler(sig, frame):
   # say("All sensors are now stopped")
    sys.exit(0)

signal.signal(signal.SIGINT, exit_handler)
signal.signal(signal.SIGTERM, exit_handler)

print(f"📁 Guardant dades contínuament a: {data_file}")

# 🔁 Bucle de lectura i registre
while True:
    try:
        timestamp = strftime('%Y-%m-%d %H:%M:%S')
        temp = round(sense.get_temperature(), 2)
        humidity = round(sense.get_humidity(), 2)
        pressure = round(sense.get_pressure(), 2)

        acc = sense.get_accelerometer_raw()
        gyro = sense.get_gyroscope_raw()
        mag = sense.get_compass_raw()

        with open(data_file, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([
                timestamp,
                temp, humidity, pressure,
                round(acc['x'], 3), round(acc['y'], 3), round(acc['z'], 3),
                round(gyro['x'], 3), round(gyro['y'], 3), round(gyro['z'], 3),
                round(mag['x'], 3), round(mag['y'], 3), round(mag['z'], 3)
            ])

    except Exception as e:
        error_msg = f"[{strftime('%Y-%m-%d %H:%M:%S')}] ERROR: {str(e)}\n"
        error_trace = traceback.format_exc()
        with open(error_file, mode='a') as errfile:
            errfile.write(error_msg)
            errfile.write(error_trace + "\n")

    sleep(1)
