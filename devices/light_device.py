import time
import requests

SERVER = "http://127.0.0.1:8000"
DEVICE_ID = "light-1"

state = {"power": "OFF"}  # OFF | ON


def register():
    data = {
        "deviceId": DEVICE_ID,
        "deviceType": "LIGHT",
        "capabilities": ["TURN_ON", "TURN_OFF"],
        "ui": {
            "title": "Light",
            "controls": [
                {"type": "button", "label": "ON", "command": "TURN_ON"},
                {"type": "button", "label": "OFF", "command": "TURN_OFF"},
            ],
        },
        "initialState": state,
    }
    r = requests.post(f"{SERVER}/devices/register", json=data, timeout=5)
    r.raise_for_status()
    print("✅ Registered:", r.json())


def push_state():
    r = requests.post(f"{SERVER}/devices/{DEVICE_ID}/state", json={"state": state}, timeout=5)
    r.raise_for_status()


def handle_command(cmd: str, payload: dict):
    global state
    if cmd == "TURN_ON":
        state["power"] = "ON"
        print("💡 Light turned ON")
        push_state()
    elif cmd == "TURN_OFF":
        state["power"] = "OFF"
        print("💡 Light turned OFF")
        push_state()
    else:
        print("⚠️ Unknown command:", cmd, payload)


def poll_commands_forever():
    print("🔄 Polling for commands...")
    while True:
        try:
            r = requests.get(f"{SERVER}/devices/{DEVICE_ID}/commands", timeout=10)
            r.raise_for_status()
            commands = r.json().get("commands", [])
            for c in commands:
                handle_command(c["command"], c.get("payload", {}))
        except Exception as e:
            print("❌ Error polling:", e)
        time.sleep(2.5)


if __name__ == "__main__":
    register()
    push_state()
    poll_commands_forever()
