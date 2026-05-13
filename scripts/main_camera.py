# /data/cubesat_bosco/scripts/main_camera.py

from picamera2 import Picamera2
from datetime import datetime
from time import sleep
import os
import signal
import sys
import traceback
from PIL import Image
from sense_hat import SenseHat
from voice_led import say



# 📂 Rutes
photo_dir = "/data/cubesat_bosco/fotos"
log_dir = "/data/cubesat_bosco/logs"
os.makedirs(photo_dir, exist_ok=True)
os.makedirs(log_dir, exist_ok=True)
error_log = os.path.join(log_dir, "errors.log")

# 📸 Inicialitza la càmera
picam2 = Picamera2()
picam2.configure(picam2.create_still_configuration())
picam2.start()

# 🟢 Mostra a la matriu LED y activa la veu
sense = SenseHat()
sense.set_rotation(270)
sense.show_message("Camera Active", scroll_speed=0.05)
say("     Camera active and running")

# 🔴 Handler de sortida
def exit_handler(sig, frame):
    sense.show_message("Camera Inactive", scroll_speed=0.05)
    say("     Camera Inactive")
    picam2.stop()
    sys.exit(0)

signal.signal(signal.SIGINT, exit_handler)
signal.signal(signal.SIGTERM, exit_handler)

print(f"📸 Fent fotos cada 30 segons a: {photo_dir}")

# 🔁 Bucle de captura
while True:
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filepath = os.path.join(photo_dir, f"photo_{timestamp}.jpg")
        picam2.capture_file(filepath)

        # 🌀 Gira la imatge 90 a l’esquerra
        img = Image.open(filepath)
        img_rotated = img.rotate(90, expand=True)
        img_rotated.save(filepath)

    except Exception as e:
        with open(error_log, "a") as errfile:
            errfile.write(f"[{datetime.now()}] CAMERA ERROR: {str(e)}\n")
            errfile.write(traceback.format_exc() + "\n")

    sleep(30)
