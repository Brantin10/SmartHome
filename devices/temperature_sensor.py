import time
import random
import requests

SERVER = "http://127.0.0.1:8000"
DEVICE_ID = "temp-1"

state = {
    "temperature": 22.0,     # current value
    "unit": "C",
    "intervalSec": 3         # update interval
}

def register():
    data = {
        "deviceId": DEVICE_ID,
        "deviceType": "TEMPERATURE_SENSOR",
        "capabilities": ["SET_INTERVAL"],   # optional command
        "ui": {
            "title": "Temperature Sensor",
            "controls": [
                {"type": "number", "label": "Interval (sec)", "command": "SET_INTERVAL", "field": "intervalSec"}
            ],
            "display": ["temperature", "unit"]
        },
        "initialState": state
    }
    r = requests.post(f"{SERVER}/devices/register", json=data, timeout=5)
    r.raise_for_status()
    print("✅ Registered temp sensor:", r.json())

def push_state():
    r = requests.post(f"{SERVER}/devices/{DEVICE_ID}/state", json={"state": state}, timeout=5)
    r.raise_for_status()

def poll_commands():
    r = requests.get(f"{SERVER}/devices/{DEVICE_ID}/commands", timeout=10)
    r.raise_for_status()
    return r.json().get("commands", [])

def handle_command(cmd: str, payload: dict):
    if cmd == "SET_INTERVAL":
        new_val = payload.get("intervalSec")
        if isinstance(new_val, (int, float)) and 1 <= new_val <= 60:
            state["intervalSec"] = int(new_val)
            print(f"⏱ Interval set to {state['intervalSec']}s")
            push_state()

def update_temperature():
    # small realistic drift
    drift = random.uniform(-0.3, 0.3)
    state["temperature"] = round(state["temperature"] + drift, 1)

if __name__ == "__main__":
    register()
    push_state()
    print("🌡 Sending temperature updates...")

    while True:
        try:
            # handle commands first
            for c in poll_commands():
                handle_command(c["command"], c.get("payload", {}))

            update_temperature()
            push_state()
            print(f"🌡 Temp = {state['temperature']}°{state['unit']}")

        except Exception as e:
            print("❌ Temp device error:", e)

        time.sleep(state["intervalSec"])
