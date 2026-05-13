import speech_recognition as sr
import subprocess
import os

AUDIO_FILE = "temp_command.wav"

# Step 1: Record using arecord (system-level, works for sure)
print("🎤 Recording via arecord...")
try:
    subprocess.run([
        "arecord", "-D", "plughw:2,0", "-f", "cd", "-t", "wav", "-d", "5", "-r", "44100", AUDIO_FILE
    ], check=True)
except subprocess.CalledProcessError as e:
    print("❌ arecord failed:", e)
    exit(1)

# Step 2: Recognize the audio
print("🧠 Recognizing voice...")
r = sr.Recognizer()

with sr.AudioFile(AUDIO_FILE) as source:
    audio = r.record(source)

try:
    command = r.recognize_google(audio)
    print("🗣️ You said:", command)
    if "bosco activate camera" in command.lower():
        print("✅ Command recognized! Taking photo...")
        os.system("libcamera-still -o /home/pi/Desktop/photo_from_voice.jpg")
    else:
        print("❌ Command not recognized.")

except sr.UnknownValueError:
    print("🤷 Could not understand the audio.")
except sr.RequestError as e:
    print("⚠️ Google Speech API error:", e)

# Clean up
os.remove(AUDIO_FILE)
