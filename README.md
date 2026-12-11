# Road Accident Detection Using Deep Learning with Automated Emergency Alert & Evidence Management

An end-to-end AI traffic control room prototype built with **Python 3.12**, **OpenCV**, **YOLOv8 + ByteTrack**, **TensorFlow/Keras (MobileNetV2 + LSTM)**, **Flask**, **Bootstrap 5**, and **SQLite**.

---

## Core Architecture & Workflow

```text
CCTV Input (Upload Video / Live Webcam / IP RTSP Stream)
  ↓
OpenCV Frame Extraction & Preprocessing (128×128 RGB, [-1, 1], 5 FPS, 16-frame window)
  ↓
YOLOv8 Vehicle Detection + ByteTrack Multi-Object Tracking (Bounding Boxes & Motion Cues)
  ↓
MobileNetV2 + LSTM Temporal Classification & Multi-Window Verification
  ↓
Unique Incident ID (INC-...) + Preliminary Severity (Low / Medium / High / Critical)
  ↓
Non-Overwriting Evidence Capture (Screenshot + Annotated Frame + Before/After MP4 Clip)
  ↓
Smart Timestamp (Video FPS / Live Timezone) + Registered Camera Location & Google Maps Link
  ↓
Emergency Alert Dispatcher (Dashboard, Simulated Demo Ambulance/Police, Email, SMS, Webhook, Retries & Cooldown)
  ↓
Control Room Acknowledgement, Severity Override & Analytics
```

---

## Project Structure

```text
├── app.py                      # Flask Control Room server, auth, MJPEG feeds & REST APIs
├── monitor_service.py          # Standalone 24/7 headless CCTV monitoring supervisor
├── config.py                   # Centralized paths, preprocessing, YOLO/LSTM & env settings
├── requirements.txt            # Python 3.12 dependencies
├── model/
│   ├── cnn_lstm_model.py       # TimeDistributed(MobileNetV2) + LSTM architecture
│   ├── train.py                # Real dataset training script
│   ├── evaluate.py             # Real validation accuracy & confusion matrix script
│   └── saved_models/           # Trained .keras weights, curves, and evaluation reports
├── utils/
│   ├── video_processor.py      # OpenCV extraction & sequence builder
│   ├── predictor.py            # Sliding-window MobileNetV2 + LSTM inference
│   ├── detector.py             # YOLOv8 + ByteTrack + LSTM fusion, cooldown & demo fallback
│   ├── severity.py             # Preliminary rule-based severity classification
│   ├── evidence_recorder.py    # Non-overwriting screenshot & before/after clip recorder
│   ├── camera_manager.py       # Upload, Webcam & IP RTSP workers with auto-reconnect
│   ├── notifier.py             # Email, SMS (Twilio env), Telegram, Webhook, retries & simulation
│   └── database.py             # 7-table relational SQLite schema & auth helpers
├── templates/                  # Bootstrap 5 Control Room templates (8 sections + login)
├── static/                     # CSS, JS, uploads/, keyframes/, evidence/
├── tests/
│   └── test_system.py          # Automated unittest suite
├── dataset/                    # Real train/val video splits (normal & accident)
├── instance/                   # SQLite database (history.db) & generated Flask secret
└── logs/                       # Rotating system log (system.log)
```

---

## Exact Commands to Run (Windows PowerShell)

### 1. Environment Check & Dependencies
```powershell
cd "c:\Users\admiin\Documents\New folder"
.\venv\Scripts\python.exe config.py
```
*(To install into a fresh Python 3.12 `venv`, run `py -3.12 -m venv venv` then `.\venv\Scripts\python.exe -m pip install -r requirements.txt`.)*

### 2. Optional: Re-Train or Evaluate the MobileNetV2 + LSTM Model
```powershell
.\venv\Scripts\python.exe -m model.train --check-only
.\venv\Scripts\python.exe -m model.train
.\venv\Scripts\python.exe -m model.evaluate
```
*(If no trained `.keras` file exists, the system automatically enters a clearly labeled `[DEMO]` heuristic mode and never fakes AI accuracy.)*

### 3. Run the Automated Test Suite
```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

### 4. Start the Traffic Control Room Dashboard
```powershell
.\venv\Scripts\python.exe app.py
```
Open **http://127.0.0.1:5000** in your browser:
- On your first visit, complete the **Create Control Room Admin** setup form (passwords are hashed with `Werkzeug`).
- **Mode A (Upload CCTV Video):** Upload a clip from `dataset/val/normal/` or `dataset/val/accident/` to verify detection, bounding boxes, evidence clips, timestamps, and simulated emergency alerts.
- **Mode B & C (Live Webcam / IP RTSP):** Switch to the **Webcam / IP RTSP** tab, register a camera (optional real GPS coordinates for Google Maps & Leaflet Map), and click **Start Monitoring**.
- **Emergency Response & Analytics:** Open any incident case file to acknowledge, mark simulated ambulance dispatch, override severity, download evidence, view the interactive map, and inspect real SQLite analytics.

---

## Optional Environment Variables for Live Voice Calls, SMS & 24/7 Service
Credentials are never hardcoded. Configure via environment variables on the host computer or server:
- `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER` (Twilio REST API for Voice Calls & SMS)
- `PUBLIC_BASE_URL` (optional HTTPS/public URL, e.g. ngrok/reverse proxy, so Twilio posts `INITIATED` -> `COMPLETED` / `FAILED` updates to `/api/twilio/status`)
- `VOICE_CALL_TEST_MODE=true` (keep `true` for safe simulated test calls; set `false` only after registering your authorized personal mobile number in **Alerts & Contacts**)
- `MONITORING_AUTO_START=true` and `WATCHDOG_INTERVAL_SECONDS=5` (24/7 supervisor settings)
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` (Email fallback, or configure in **Alerts & Contacts**)
- `ALERT_SIMULATION_MODE=true` (safe demo mode enabled by default for external contacts)

---

## Deploying 24/7 CCTV Monitoring on an Always-On Computer or Server

You can run continuous CCTV monitoring either embedded inside `app.py` (default when `MONITORING_AUTO_START=true`) or as a standalone headless worker using `monitor_service.py` (which watches all cameras marked `24/7 Auto-Start`, restarts failed camera workers automatically, and performs clean shutdown on `SIGINT`/`SIGTERM`):

```powershell
# Verify readiness before starting 24/7 monitoring
.\venv\Scripts\python.exe monitor_service.py --check

# Run continuous headless CCTV monitoring + incident dispatch
.\venv\Scripts\python.exe monitor_service.py
```

### Windows Always-On Setup (Task Scheduler / NSSM)
1. Store Twilio credentials in Windows System/User Environment Variables (`TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER`).
2. Create a Task Scheduler task triggered **At startup** running `c:\Users\admiin\Documents\New folder\venv\Scripts\python.exe` with argument `app.py` (or `monitor_service.py` for headless worker separation), working directory set to the project folder, and *"Restart task if it fails every 1 minute"* enabled.

### Linux Server Setup (`systemd`)
Create `/etc/systemd/system/accident-monitor.service`:
```ini
[Unit]
Description=24/7 AI Road Accident CCTV Monitor
After=network-online.target

[Service]
WorkingDirectory=/opt/accident-detection
EnvironmentFile=/etc/accident-detection.env
ExecStart=/opt/accident-detection/venv/bin/python monitor_service.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```
Enable with `sudo systemctl enable --now accident-monitor` and inspect logs in `logs/system.log` or via `GET /api/monitoring/health`.
