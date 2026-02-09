import time
import requests

SERVER = "http://127.0.0.1:8000"
DEVICE_ID = "alarm-1"

state = {
    "armed": False,
    "triggered": False,
    "lastEvent": "None"
}

def register():
    data = {
        "deviceId": DEVICE_ID,
        "deviceType": "ALARM_SYSTEM",
        "capabilities": ["ARM", "DISARM", "TRIGGER", "RESET"],
        "ui": {
            "title": "Alarm System",
            "controls": [
                {"type": "button", "label": "Arm", "command": "ARM"},
                {"type": "button", "label": "Disarm", "command": "DISARM"},
                {"type": "button", "label": "Trigger (demo)", "command": "TRIGGER"},
                {"type": "button", "label": "Reset", "command": "RESET"}
            ],
            "display": ["armed", "triggered", "lastEvent"]
        },
        "initialState": state
    }
    r = requests.post(f"{SERVER}/devices/register", json=data, timeout=5)
    r.raise_for_status()
    print("✅ Registered alarm:", r.json())

def push_state():
    r = requests.post(f"{SERVER}/devices/{DEVICE_ID}/state", json={"state": state}, timeout=5)
    r.raise_for_status()

def poll_commands():
    r = requests.get(f"{SERVER}/devices/{DEVICE_ID}/commands", timeout=10)
    r.raise_for_status()
    return r.json().get("commands", [])

def handle_command(cmd: str, payload: dict):
    if cmd == "ARM":
        state["armed"] = True
        state["lastEvent"] = "Armed"
        print("🔒 Alarm armed")
        push_state()

    elif cmd == "DISARM":
        state["armed"] = False
        state["triggered"] = False
        state["lastEvent"] = "Disarmed"
        print("🔓 Alarm disarmed")
        push_state()

    elif cmd == "TRIGGER":
        if state["armed"]:
            state["triggered"] = True
            state["lastEvent"] = "Triggered!"
            print("🚨 Alarm TRIGGERED")
            push_state()
        else:
            state["lastEvent"] = "Trigger ignored (not armed)"
            push_state()

    elif cmd == "RESET":
        state["triggered"] = False
        state["lastEvent"] = "Reset"
        print("✅ Alarm reset")
        push_state()

    else:
        print("⚠️ Unknown alarm command:", cmd, payload)

if __name__ == "__main__":
    register()
    push_state()
    print("🔄 Alarm waiting for commands...")

    while True:
        try:
            for c in poll_commands():
                handle_command(c["command"], c.get("payload", {}))
        except Exception as e:
            print("❌ Alarm device error:", e)
        time.sleep(2.0)
