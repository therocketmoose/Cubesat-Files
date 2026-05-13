import importlib.util
import os
import subprocess
import sys
import time

SCRIPT_VOICE_LED = "/data/cubesat_bosco/scripts/voice_led.py"
SERVICES = {
    "camera": "Camera is capturing images every 30 seconds.",
    "main": "Sensors are collecting data correctly.",
    "gps": "GPS is active.",
    "lora": "LoRa communication is running."
}

# Load say() from voice_led.py
spec = importlib.util.spec_from_file_location("voice_led", SCRIPT_VOICE_LED)
voice_led = importlib.util.module_from_spec(spec)
spec.loader.exec_module(voice_led)
say = voice_led.say

def is_service_active(service_name):
    try:
        result = subprocess.run(
            ["systemctl", "is-active", f"{service_name}.service"],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip() == "active"
    except subprocess.CalledProcessError:
        return False

def run_command(command):
    if command not in ["start", "stop", "status"]:
        print("Usage: python3 manager.py [start|stop|status]")
        return

    if command == "start":
        say("startup")  # Aquesta veu ara és local

    for service in SERVICES:
        full_name = f"{service}.service"
        try:
            subprocess.run(["sudo", "systemctl", command, full_name], check=True)
            if command == "start" and is_service_active(service):
                say(SERVICES[service])
            print(f"✅ {full_name} → {command} OK")
        except subprocess.CalledProcessError:
            print(f"❌ {full_name} → {command} FAILED")
            if command == "start":
                say(f"{service.capitalize()} service failed.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 manager.py [start|stop|status]")
    else:
        run_command(sys.argv[1])
