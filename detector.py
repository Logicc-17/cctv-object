import time
import logging

import cv2
from ultralytics import YOLO

import config
import face_db
import face_recognizer
import telegram_alert

logger = logging.getLogger(__name__)


class Detector:
    def __init__(self):
        logger.info("Loading YOLO model from %s", config.MODEL_PATH)
        self.model = YOLO(config.MODEL_PATH)
        self.face_rec = face_recognizer.FaceRecognizer()
        self.last_alert_time = {}
        logger.info("Detector initialized (tolerance=%.2f, cooldown=%ds)",
                     config.FACE_RECOGNITION_TOLERANCE, config.FACE_MATCH_COOLDOWN_SECONDS)

    def run(self):
        cap = cv2.VideoCapture(config.CAMERA_SOURCE)
        if not cap.isOpened():
            logger.error("Could not open camera source: %s", config.CAMERA_SOURCE)
            raise RuntimeError("Could not open camera")

        logger.info("Camera opened successfully")
        logger.info("System running. Press 'q' to quit.")

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    logger.warning("Failed to read frame from camera")
                    break

                results = self.model(frame, verbose=False)
                result = results[0]

                person_boxes = self._get_person_boxes(result)
                if person_boxes:
                    self._process_faces(frame, person_boxes)

                annotated = result.plot()
                cv2.imshow("CCTV Detection", annotated)

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    logger.info("Quit signal received")
                    break
        finally:
            cap.release()
            cv2.destroyAllWindows()
            logger.info("Camera released, system stopped")

    def _get_person_boxes(self, result):
        boxes = []
        for box in result.boxes:
            class_id = int(box.cls[0])
            class_name = self.model.names[class_id]
            if class_name == "person":
                confidence = float(box.conf[0])
                if confidence >= config.CONFIDENCE_THRESHOLD:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    boxes.append((x1, y1, x2, y2, confidence))
        return boxes

    def _process_faces(self, frame, person_boxes):
        for x1, y1, x2, y2, conf in person_boxes:
            person_roi = frame[y1:y2, x1:x2]
            detections = self.face_rec.detect_and_recognize(person_roi)

            for det in detections:
                pt, pr, pb, pl = det["location"]
                global_location = (y1 + pt, x1 + pr, y1 + pb, x1 + pl)

                snapshot_path = self.face_rec.save_face_snapshot(frame, global_location, det["person_id"])

                if det["is_known"]:
                    self._handle_known_person(det["name"], det["person_id"], snapshot_path)
                else:
                    self._handle_unknown_person(det["person_id"], snapshot_path)

    def _handle_known_person(self, name: str, person_id: int, snapshot_path: str):
        face_db.update_last_seen(person_id)
        face_db.log_event(person_id, snapshot_path)

        if self._should_alert(person_id):
            telegram_alert.send_known_person_alert(name, snapshot_path)
            self.last_alert_time[person_id] = time.time()
            logger.info("[ALERT] %s is at your door", name)

    def _handle_unknown_person(self, person_id: int, snapshot_path: str):
        face_db.update_last_seen(person_id)
        face_db.log_event(person_id, snapshot_path)

        if self._should_alert(person_id):
            telegram_alert.send_unknown_person_alert(snapshot_path)
            self.last_alert_time[person_id] = time.time()
            logger.info("[ALERT] Unknown person detected (ID: %d). Assign name in web dashboard.", person_id)

    def _should_alert(self, person_id: int) -> bool:
        last = self.last_alert_time.get(person_id, 0)
        return (time.time() - last) >= config.FACE_MATCH_COOLDOWN_SECONDS
