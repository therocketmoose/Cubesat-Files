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

    # Estimate duration
    estimated_duration = max(3, len(message) / 13)
    led_thread = threading.Thread(target=_led_animation, args=(estimated_duration,))
    led_thread.start()
    os.system(f"mpg123 -a hw:1,0 {filepath} > /dev/null 2>&1")
    led_thread.join()

# --- Actions ---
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
    say("System will shut down now.")
    sense.show_message("SHUTDOWN", text_colour=[255, 0, 0])
    os.system("sudo shutdown now")

def report_temperature():
    temp = sense.get_temperature()
    say(f"The current temperature is {temp:.1f} degrees Celsius")

def report_pressure():
    press = sense.get_pressure()
    say(f"The current pressure is {press:.1f} hectopascals")

def report_humidity():
    hum = sense.get_humidity()
    say(f"The current humidity is {hum:.1f} percent")

def report_z_acceleration():
    z = sense.get_accelerometer_raw()['z']
    say(f"The Z acceleration is {z:.2f} g")

# --- Main logic ---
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

        cmd = command.lower()
        if "bosco activate camera" in cmd:
            say("Understood. Activating camera.")
            activate_camera()
        elif "bosco reboot the system" in cmd:
            reboot_system()
        elif "bosco shutdown system" in cmd:
            shutdown_system()
        elif "bosco what is the temperature" in cmd:
            report_temperature()
        elif "bosco tell me the pressure" in cmd:
            report_pressure()
        elif "bosco tell me the humidity" in cmd:
            report_humidity()
        elif "bosco what is the z acceleration" in cmd:
            report_z_acceleration()
        else:
            say("I'm sorry. I didn't understand the command.")

    except sr.UnknownValueError:
        say("Sorry, I couldn't understand that.")
    except sr.RequestError as e:
        say("There was an error connecting to the speech service.")

    if os.path.exists(AUDIO_FILE):
        os.remove(AUDIO_FILE)

# --- Initial message ---
say("Hello, I am Bosco. Voice command is activated.")

# --- Run loop ---
while True:
    listen_and_respond()
    time.sleep(1)
