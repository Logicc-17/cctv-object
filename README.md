# CCTV Object Detection & Face Recognition

Real-time human detection and face recognition for CCTV video feeds with Telegram alerts and a web dashboard.

## Features

- **Human detection** — YOLOv11 detects people in real-time
- **Face recognition** — identifies known vs unknown people
- **Telegram alerts** — get notified when someone is at your door
- **Web dashboard** — manage people and view detection events at `localhost:5000`
- **Auto-registration** — unknown faces are saved automatically, then named via the web UI
- **Event logging** — all detections are stored in SQLite with timestamps and snapshots
- **Structured logging** — logs to both console and `cctv.log` file

## Requirements

- Python 3.13+
- CUDA-capable GPU (optional, for acceleration)
- Telegram bot (for alerts)

## Installation

```bash
git clone https://github.com/Logicc-17/cctv-object.git
cd cctv-object
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Telegram Bot Setup

1. Message [@BotFather](https://t.me/BotFather) on Telegram to create a bot and get the token
2. Get your chat ID by messaging [@userinfobot](https://t.me/userinfobot)
3. Set environment variables:

```bash
export TELEGRAM_BOT_TOKEN="your_bot_token"
export TELEGRAM_CHAT_ID="your_chat_id"
```

## Usage

### Run everything with one command

```bash
python main.py
```

This starts both the detector and the web dashboard. Press `q` in the video window to stop.

### Register faces via CLI

```bash
# From a photo
python register.py "John" --image photo.jpg

# From the webcam
python register.py "John"
```

## Configuration

All settings are in `config.py` or via environment variables:

| Variable | Default | Description |
|---|---|---|
| `CAMERA_SOURCE` | `0` | Camera index, video file path, or RTSP URL |
| `MODEL_PATH` | `yolo11n.pt` | YOLOv11 model weights |
| `CONFIDENCE_THRESHOLD` | `0.5` | Minimum detection confidence |
| `TELEGRAM_BOT_TOKEN` | | Telegram bot token |
| `TELEGRAM_CHAT_ID` | | Telegram chat ID |
| `FACE_TOLERANCE` | `0.6` | Face matching strictness (lower = stricter) |
| `FACE_COOLDOWN` | `60` | Seconds between alerts for same person |

## Logging

Logs are written to stdout and `cctv.log`. Log levels:
- `INFO` — normal operations (detections, alerts, registrations)
- `WARNING` — Telegram not configured, frame read issues
- `ERROR` — camera failures, API errors
- `DEBUG` — detailed diagnostic info (in log file only)

## Project Structure

```
cctv-object/
├── main.py                   # Single entry point (detector + web)
├── detector.py               # Detection + recognition + alerts
├── web_app.py                # Flask web dashboard
├── register.py               # CLI face registration tool
├── face_db.py                # SQLite database operations
├── face_recognizer.py        # Face detection and recognition logic
├── telegram_alert.py         # Telegram notification sender
├── config.py                 # Configuration settings
├── logging_config.py         # Structured logging setup
├── templates/
│   └── index.html            # Web dashboard UI
├── yolo11n.pt                # Pre-trained YOLOv11-nano weights
├── requirements.txt
├── LICENSE
└── README.md
```

## License

MIT License - see [LICENSE](LICENSE) for details.
