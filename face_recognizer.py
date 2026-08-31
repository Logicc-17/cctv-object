import os
import logging

import cv2
import numpy as np
import face_recognition

import config
import face_db

logger = logging.getLogger(__name__)


class FaceRecognizer:
    def __init__(self):
        self.known_people = face_db.get_all_known_encodings()
        self.tolerance = config.FACE_RECOGNITION_TOLERANCE
        logger.info("Face recognizer loaded %d known faces", len(self.known_people))

    def reload_known_faces(self):
        self.known_people = face_db.get_all_known_encodings()

    def detect_and_recognize(self, frame: np.ndarray):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb, model="hog")
        face_encodings = face_recognition.face_encodings(rgb, face_locations)

        detections = []
        for location, encoding in zip(face_locations, face_encodings):
            match = self._find_match(encoding)

            if match:
                detections.append({
                    "person_id": match["id"],
                    "name": match["name"],
                    "location": location,
                    "is_known": match["is_registered"],
                })
            else:
                person_id = face_db.save_face_encoding(encoding)
                self.reload_known_faces()
                detections.append({
                    "person_id": person_id,
                    "name": "Unknown",
                    "location": location,
                    "is_known": False,
                })
                logger.info("New unknown face saved (ID: %d)", person_id)

        return detections

    def _find_match(self, encoding: np.ndarray):
        if not self.known_people:
            return None

        best_match = None
        best_distance = float("inf")

        for person in self.known_people:
            distances = face_recognition.face_distance([person["encoding"]], encoding)
            distance = distances[0]
            if distance < self.tolerance and distance < best_distance:
                best_distance = distance
                best_match = {
                    "id": person["id"],
                    "name": person["name"],
                    "is_registered": person["name"] != "Unknown",
                }

        return best_match

    def save_face_snapshot(self, frame: np.ndarray, location, person_id: int):
        top, right, bottom, left = location
        padding = 20
        h, w = frame.shape[:2]
        top = max(0, top - padding)
        right = min(w, right + padding)
        bottom = min(h, bottom + padding)
        left = max(0, left - padding)

        face_img = frame[top:bottom, left:right]
        path = os.path.join(config.SNAPSHOTS_DIR, f"person_{person_id}_{cv2.getTickCount()}.jpg")
        cv2.imwrite(path, face_img)
        return path
