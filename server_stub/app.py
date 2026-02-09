from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Any
from datetime import datetime
from fastapi.responses import HTMLResponse


app = FastAPI(title="Interactive House - Fake Server")

# In-memory "database" (for now)
devices: Dict[str, Dict[str, Any]] = {}
command_queues: Dict[str, List[Dict[str, Any]]] = {}


class RegisterDevice(BaseModel):
    deviceId: str
    deviceType: str
    capabilities: list[str] = []
    ui: dict = {}
    initialState: dict = {}


class DeviceStateUpdate(BaseModel):
    state: dict


class CommandRequest(BaseModel):
    command: str
    payload: dict = {}


@app.post("/devices/register")
def register_device(data: RegisterDevice):
    devices[data.deviceId] = {
        "deviceId": data.deviceId,
        "deviceType": data.deviceType,
        "capabilities": data.capabilities,
        "ui": data.ui,
        "state": data.initialState,
        "lastSeen": datetime.utcnow().isoformat(),
    }
    command_queues.setdefault(data.deviceId, [])
    return {"ok": True, "message": "Device registered", "device": devices[data.deviceId]}


@app.get("/devices")
def list_devices():
    return {"devices": list(devices.values())}


@app.get("/devices/{device_id}/commands")
def get_commands(device_id: str):
    if device_id not in devices:
        raise HTTPException(status_code=404, detail="Unknown device")
    devices[device_id]["lastSeen"] = datetime.utcnow().isoformat()

    queue = command_queues.get(device_id, [])
    command_queues[device_id] = []  # clear after reading (simple model)
    return {"commands": queue}


@app.post("/devices/{device_id}/state")
def update_state(device_id: str, data: DeviceStateUpdate):
    if device_id not in devices:
        raise HTTPException(status_code=404, detail="Unknown device")
    devices[device_id]["state"] = data.state
    devices[device_id]["lastSeen"] = datetime.utcnow().isoformat()
    return {"ok": True, "state": devices[device_id]["state"]}


@app.post("/devices/{device_id}/command")
def send_command(device_id: str, data: CommandRequest):
    if device_id not in devices:
        raise HTTPException(status_code=404, detail="Unknown device")
    cmd = {"command": data.command, "payload": data.payload, "ts": datetime.utcnow().isoformat()}
    command_queues.setdefault(device_id, []).append(cmd)
    return {"ok": True, "queued": cmd}

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    return """
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <title>Interactive House - Dashboard</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 24px; }
    h1 { margin-bottom: 6px; }
    .sub { color: #555; margin-bottom: 20px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 14px; }
    .card { border: 1px solid #ddd; border-radius: 10px; padding: 14px; }
    .title { display: flex; justify-content: space-between; align-items: center; }
    .pill { font-size: 12px; padding: 3px 8px; border-radius: 999px; border: 1px solid #ccc; color: #333; }
    pre { background: #f7f7f7; padding: 10px; border-radius: 8px; overflow-x: auto; }
    .row { display:flex; gap:8px; margin-top:10px; flex-wrap: wrap; }
    button { padding: 8px 10px; border-radius: 8px; border: 1px solid #ccc; background: #fff; cursor: pointer; }
    button:hover { background: #f0f0f0; }
    select, input { padding: 8px; border-radius: 8px; border: 1px solid #ccc; }
    .small { font-size: 12px; color: #666; margin-top: 6px; }
  </style>
</head>
<body>
  <h1>Interactive House Dashboard</h1>
  <div class="sub">
    Live view of registered devices. Auto-refresh every 2 seconds.
    (Developer docs are at <a href="/docs">/docs</a>)
  </div>

  <div id="status" class="small"></div>
  <div id="grid" class="grid"></div>

<script>
  async function fetchJSON(url) {
    const res = await fetch(url);
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  }

  function guessButtons(device) {
    // Try to use device.ui.controls if present
    const controls = (device.ui && device.ui.controls) ? device.ui.controls : [];
    const buttons = controls.filter(c => c.type === "button");

    // If no UI provided, fall back to capabilities
    if (buttons.length > 0) return buttons.map(b => ({ label: b.label, command: b.command }));
    const caps = device.capabilities || [];
    return caps.slice(0, 4).map(c => ({ label: c, command: c }));
  }

  async function sendCommand(deviceId, command) {
    await fetch(`/devices/${deviceId}/command`, {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({ command: command, payload: {} })
    });
    // Refresh after sending
    await loadDevices();
  }

  function card(device) {
    const buttons = guessButtons(device);

    const statePretty = JSON.stringify(device.state ?? {}, null, 2);
    const uiPretty = JSON.stringify(device.ui ?? {}, null, 2);

    return `
      <div class="card">
        <div class="title">
          <div><b>${device.deviceId}</b></div>
          <div class="pill">${device.deviceType}</div>
        </div>
        <div class="small">Last seen: ${device.lastSeen ?? "n/a"}</div>

        <h4>State</h4>
        <pre>${statePretty}</pre>

        <div class="row">
          ${buttons.map(b => `<button onclick="sendCommand('${device.deviceId}', '${b.command}')">${b.label}</button>`).join("")}
        </div>

        <details style="margin-top:10px;">
          <summary>UI JSON</summary>
          <pre>${uiPretty}</pre>
        </details>
      </div>
    `;
  }

  async function loadDevices() {
    try {
      const data = await fetchJSON("/devices");
      const devices = data.devices || [];
      document.getElementById("status").innerText = `Devices online: ${devices.length}`;

      const html = devices.length
        ? devices.map(card).join("")
        : `<div class="card"><b>No devices registered yet.</b><div class="small">Start your device scripts (light, temp, coffee, alarm).</div></div>`;

      document.getElementById("grid").innerHTML = html;
    } catch (e) {
      document.getElementById("status").innerText = "Error: " + e;
    }
  }

  // expose sendCommand globally for onclick
  window.sendCommand = sendCommand;

  loadDevices();
  setInterval(loadDevices, 2000);
</script>
</body>
</html>
"""

