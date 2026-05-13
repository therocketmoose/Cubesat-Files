import speech_recognition as sr
import subprocess
import os
from datetime import datetime
import time
import threading
from gtts import gTTS
from sense_hat import SenseHat

AUDIO_FILE = "/tmp/voice_command.wav"
sense = SenseHat()
sense.set_rotation(90)

# --- LED mouth animation ---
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

# --- TTS + LED sync ---
def say(message):
    print(f"🗣️ Speaking: {message}")
    tts = gTTS(text=message, lang='en')
    filepath = f"/tmp/voice_{datetime.now().strftime('%H%M%S')}.mp3"
    tts.save(filepath)
    estimated_duration = max(3, len(message) / 13)
    led_thread = threading.Thread(target=_led_animation, args=(estimated_duration,))
    led_thread.start()
    os.system(f"mpg123 -a hw:1,0 {filepath} > /dev/null 2>&1")
    led_thread.join()

# --- Funcions d'acció ---
def activate_camera():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = f"/home/pi/Desktop/photo_{timestamp}.jpg"
    os.system(f"libcamera-still -o {filepath}")
    print(f"📸 Photo captured at {filepath}")

def reboot_system():
    say("System will reboot now.")
    sense.show_message("REBOOT", text_colour=[255, 0, 0])
    os.system("sudo reboot")

def shutdown_system():
    say("System will shutdown now.")
    sense.show_message("SHUTDOWN", text_colour=[255, 0, 0])
    os.system("sudo shutdown now")

def status_report():
    temp = round(sense.get_temperature(), 1)
    hum = round(sense.get_humidity(), 1)
    pres = round(sense.get_pressure(), 1)
    z = round(sense.get_accelerometer_raw()['z'], 2)
    message = (
        f"The temperature is {temp} Celsius, humidity is {hum} percent, "
        f"pressure is {pres} hectopascals, Z acceleration is {z} g."
    )
    say(message)

# --- Processar la comanda ---
def process_command(command):
    cl = command.lower()
    print(f"🔍 Debug: Processing command text: '{cl}'")

    if "shutdown" in cl or "shut down" in cl:
        shutdown_system()
    elif "reboot" in cl:
        reboot_system()
    elif "temperature" in cl:
        temp = round(sense.get_temperature(), 1)
        say(f"The current temperature is {temp} degrees Celsius")
    elif "humidity" in cl:
        hum = round(sense.get_humidity(), 1)
        say(f"The current humidity is {hum} percent")
    elif "pressure" in cl:
        pres = round(sense.get_pressure(), 1)
        say(f"The current pressure is {pres} hectopascals")
    elif "z acceleration" in cl or "zed acceleration" in cl:
        z = round(sense.get_accelerometer_raw()['z'], 2)
        say(f"The Z acceleration is {z} G")
    elif "activate camera" in cl:
        say("Understood. Activating camera.")
        activate_camera()
    elif "clear the screen" in cl:
        sense.clear()
        say("Screen cleared")
    elif "status report" in cl or "status" in cl:
        status_report()
    elif "time" in cl:
        now = datetime.now().strftime("%H:%M")
        say(f"The time is {now}")
    else:
        say("I'm sorry. I didn't understand the command.")

# --- Escoltar i respondre ---
def listen_and_respond():
    print("🎤 Recording voice...")
    try:
        subprocess.run([
            "arecord", "-D", "plughw:2,0", "-f", "S16_LE", "-c", "1", "-r", "16000",
            "-t", "wav", "-d", "5", AUDIO_FILE
        ], check=True)
    except subprocess.CalledProcessError as e:
        print("❌ arecord failed:", e)
        return

    r = sr.Recognizer()
    with sr.AudioFile(AUDIO_FILE) as source:
        audio = r.record(source)

    try:
        command = r.recognize_google(audio)
        print("🗣️ You said:", command)
        process_command(command)

    except sr.UnknownValueError:
        say("Sorry, I couldn't understand that.")
    except sr.RequestError as e:
        say("There was an error connecting to the speech service.")

    if os.path.exists(AUDIO_FILE):
        os.remove(AUDIO_FILE)

# --- Missatge inicial + bucle principal ---
say("Hello, I am Bosco. Voice command is activated.")
while True:
    listen_and_respond()
    time.sleep(1)
