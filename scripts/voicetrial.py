from gtts import gTTS
from sense_hat import SenseHat
import os
import threading
import time
from datetime import datetime

sense = SenseHat()
sense.set_rotation(90)

def _led_animation(duration_sec=3):
    boca1 = [
        [0,0,0,0,0,0,0,0],
        [0,0,1,1,1,1,0,0],
        [0,1,0,0,0,0,1,0],
        [1,0,0,0,0,0,0,1],
        [1,0,0,0,0,0,0,1],
        [0,1,0,0,0,0,1,0],
        [0,0,1,1,1,1,0,0],
        [0,0,0,0,0,0,0,0]
    ]
    boca2 = [
        [0,0,0,0,0,0,0,0],
        [0,0,1,1,1,1,0,0],
        [0,1,0,0,0,0,1,0],
        [1,0,0,0,0,0,0,1],
        [1,0,1,1,1,1,0,1],
        [0,1,0,0,0,0,1,0],
        [0,0,1,1,1,1,0,0],
        [0,0,0,0,0,0,0,0]
    ]

    def convert(pix, color=(0, 255, 0), bg=(0, 0, 0)):
        return [color if v else bg for row in pix for v in row]

    t_start = time.time()
    while time.time() - t_start < duration_sec:
        sense.set_pixels(convert(boca1))
        time.sleep(0.25)
        sense.set_pixels(convert(boca2))
        time.sleep(0.25)
    sense.clear()

def say(message):
    print(f"🗣️ Speaking: {message}")
    tts = gTTS(text=message, lang='en')
    filepath = f"/tmp/voice_{datetime.now().strftime('%H%M%S')}.mp3"
    tts.save(filepath)

    # Estimar durada: 13 caràcters/segon (ajustable)
    estimated_duration = max(3, len(message) / 13)

    led_thread = threading.Thread(target=_led_animation, args=(estimated_duration,))
    led_thread.start()

    os.system(f"mpg123 {filepath}")
    led_thread.join()

# Exemple d’ús:
say(". Helloo! I am Bosco. Voice system is now active.")
say("Camera is capturing images every 30 seconds.")
say("Sensors are collecting data correctly.")
say("Telemetry systems are working correctly.")
say("Mission initialized successfully.")
