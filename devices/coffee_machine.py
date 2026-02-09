import time
import requests

SERVER = "http://127.0.0.1:8000"
DEVICE_ID = "coffee-1"

state = {
    "status": "IDLE",      # IDLE | BREWING | DONE | ERROR
    "progress": 0,         # 0..100
    "cupsMade": 0
}

BREW_SECONDS = 10  # fast for demo

def register():
    data = {
        "deviceId": DEVICE_ID,
        "deviceType": "COFFEE_MACHINE",
        "capabilities": ["START_BREW", "RESET"],
        "ui": {
            "title": "Coffee Machine",
            "controls": [
                {"type": "button", "label": "Start Brew", "command": "START_BREW"},
                {"type": "button", "label": "Reset", "command": "RESET"}
            ],
            "display": ["status", "progress", "cupsMade"]
        },
        "initialState": state
    }
    r = requests.post(f"{SERVER}/devices/register", json=data, timeout=5)
    r.raise_for_status()
    print("✅ Registered coffee machine:", r.json())

def push_state():
    r = requests.post(f"{SERVER}/devices/{DEVICE_ID}/state", json={"state": state}, timeout=5)
    r.raise_for_status()

def poll_commands():
    r = requests.get(f"{SERVER}/devices/{DEVICE_ID}/commands", timeout=10)
    r.raise_for_status()
    return r.json().get("commands", [])

def start_brew():
    if state["status"] != "IDLE":
        return
    print("☕ Brewing started")
    state["status"] = "BREWING"
    state["progress"] = 0
    push_state()

    # simulate brewing
    for i in range(BREW_SECONDS):
        time.sleep(1)
        state["progress"] = int(((i + 1) / BREW_SECONDS) * 100)
        push_state()

    state["status"] = "DONE"
    state["cupsMade"] += 1
    push_state()
    print("✅ Brewing done")

def reset():
    print("🔄 Coffee machine reset")
    state["status"] = "IDLE"
    state["progress"] = 0
    push_state()

def handle_command(cmd: str, payload: dict):
    if cmd == "START_BREW":
        start_brew()
    elif cmd == "RESET":
        reset()
    else:
        print("⚠️ Unknown coffee command:", cmd, payload)

if __name__ == "__main__":
    register()
    push_state()
    print("🔄 Coffee machine waiting for commands...")

    while True:
        try:
            for c in poll_commands():
                handle_command(c["command"], c.get("payload", {}))
        except Exception as e:
            print("❌ Coffee device error:", e)
        time.sleep(1.5)
