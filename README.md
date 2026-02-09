# Interactive House – Device Team (Fake Server + Simulated Devices)

This repository contains a working **Interactive House** prototype for the **Device Team**:
- A **Fake Smart Home Server** (FastAPI) with a built-in **Dashboard UI**
- 4 simulated devices that register to the server and exchange commands/state:
  - Light (`light-1`)
  - Temperature Sensor (`temp-1`)
  - Coffee Machine (`coffee-1`)
  - Alarm System (`alarm-1`)

The Dashboard allows monitoring device state and sending commands via buttons.

---

## Project Structure

SmartHome/
server_stub/
app.py
devices/
light_device.py
temperature_sensor.py
coffee_machine.py
alarm_system.py
README.md
.venv/ (created locally)


---

## Requirements

- Windows (PowerShell)
- Python 3.11+ recommended
- VS Code (or any editor)

Python packages:
- fastapi
- uvicorn
- requests

---

## Setup (first time)

Open PowerShell in the project folder:

```powershell
cd C:\Users\oliver\Desktop\SmartHome


## Run the program

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install fastapi uvicorn requests

If PowerShell blocks activation, run (once):
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

Run the System (5 terminals)

Open 5 PowerShell terminals in the same folder:
python -m uvicorn server_stub.app:app --reload --port 8000
python devices/light_device.py
python devices/temperature_sensor.py
python devices/coffee_machine.py
python devices/alarm_system.py

Open the Web Dashboard (Live Server URL)

Paste this into your browser:

✅ Dashboard (main UI):
http://127.0.0.1:8000/dashboard

✅ API Docs (developer/testing UI):
http://127.0.0.1:8000/docs



How It Works (Quick Explanation)

Each device starts and registers itself to the server.

Devices send their initial state and a simple UI metadata structure (buttons, etc.).

The server stores device state in memory.

The Dashboard queries GET /devices every 2 seconds and displays everything.

When you click a button on the Dashboard, it sends a command to the server:

POST /devices/{device_id}/command

Devices poll for commands:

GET /devices/{device_id}/commands

When devices execute a command, they push a state update:

POST /devices/{device_id}/state

Demo Commands (from Dashboard)

Light: ON / OFF

Coffee Machine: Start Brew / Reset

Alarm: Arm / Disarm / Trigger (demo) / Reset

Temperature: Auto-updates every few seconds (interval shown in state)

Stopping the System

To stop the server or any device:

Click the terminal window and press: CTRL + C

Notes

This is a prototype / fake server (in-memory only).

Devices and UI metadata are designed so they can later connect to the real server implementation.