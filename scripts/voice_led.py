from sense_hat import SenseHat
import os
import threading
import time

sense = SenseHat()
sense.set_rotation(270)

def _led_animation():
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

    def convert_pattern(pattern, color=(0, 255, 0), bg=(0, 0, 0)):
        flat = []
        for row in pattern:
            for pixel in row:
                flat.append(color if pixel else bg)
        return flat

    for _ in range(5):
        sense.set_pixels(convert_pattern(boca1))
        time.sleep(0.2)
        sense.set_pixels(convert_pattern(boca2))
        time.sleep(0.2)
    sense.clear()

def say(text):
    if text == "startup":
        led_thread = threading.Thread(target=_led_animation)
        led_thread.start()
        os.system("mpg123 /data/cubesat_bosco/audio/welcome.mp3")
        led_thread.join()
