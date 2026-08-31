import os

CAMERA_SOURCE = int(os.getenv("CAMERA_SOURCE", "0"))
MODEL_PATH = os.getenv("MODEL_PATH", "yolo11n.pt")
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.5"))

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

FACE_RECOGNITION_TOLERANCE = float(os.getenv("FACE_TOLERANCE", "0.6"))
FACE_MATCH_COOLDOWN_SECONDS = int(os.getenv("FACE_COOLDOWN", "60"))

DATABASE_PATH = os.getenv("DATABASE_PATH", "cctv.db")

KNOWN_FACES_DIR = os.getenv("KNOWN_FACES_DIR", "known_faces")
SNAPSHOTS_DIR = os.getenv("SNAPSHOTS_DIR", "snapshots")

os.makedirs(KNOWN_FACES_DIR, exist_ok=True)
os.makedirs(SNAPSHOTS_DIR, exist_ok=True)
