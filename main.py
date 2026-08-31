import sys
import signal
import threading
import logging

from logging_config import setup_logging
import face_db
from detector import Detector
from web_app import create_app

logger = logging.getLogger(__name__)


def run_web_app(app):
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)


def main():
    setup_logging()
    logger.info("Starting CCTV Detection System")

    face_db.init_db()
    logger.info("Database initialized")

    detector = Detector()
    app = create_app()

    web_thread = threading.Thread(target=run_web_app, args=(app,), daemon=True)
    web_thread.start()
    logger.info("Web dashboard running at http://localhost:5000")

    def shutdown(sig, frame):
        logger.info("Shutting down")
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    logger.info("Detector starting (camera: %s)", face_db.config.CAMERA_SOURCE if hasattr(face_db, "config") else "0")
    detector.run()


if __name__ == "__main__":
    main()
