import argparse
import os
import sys
import logging

import cv2
import face_recognition

import config
import face_db
from logging_config import setup_logging

logger = logging.getLogger(__name__)


def register_from_image(image_path: str, name: str):
    if not os.path.exists(image_path):
        logger.error("Image not found at %s", image_path)
        sys.exit(1)

    image = face_recognition.load_image_file(image_path)
    encodings = face_recognition.face_encodings(image)

    if not encodings:
        logger.error("No face found in the image")
        sys.exit(1)

    if len(encodings) > 1:
        logger.warning("%d faces found, using the first one", len(encodings))

    person_id = face_db.save_face_encoding(encodings[0], image_path)
    face_db.update_person_name(person_id, name)
    logger.info("Registered '%s' with ID %d", name, person_id)


def register_from_camera(name: str):
    cap = cv2.VideoCapture(config.CAMERA_SOURCE)
    if not cap.isOpened():
        logger.error("Could not open camera")
        sys.exit(1)

    print("Press SPACE to capture, ESC to cancel")
    while True:
        ret, frame = cap.read()
        if not ret:
            logger.error("Failed to read frame")
            break

        cv2.imshow("Register Face - Press SPACE", frame)
        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            logger.info("Registration cancelled")
            break
        elif key == 32:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            encodings = face_recognition.face_encodings(rgb)

            if not encodings:
                print("No face detected, try again")
                continue

            save_path = os.path.join(config.KNOWN_FACES_DIR, f"{name}_{cv2.getTickCount()}.jpg")
            cv2.imwrite(save_path, frame)

            person_id = face_db.save_face_encoding(encodings[0], save_path)
            face_db.update_person_name(person_id, name)
            logger.info("Registered '%s' with ID %d", name, person_id)
            break

    cap.release()
    cv2.destroyAllWindows()


def main():
    setup_logging()

    parser = argparse.ArgumentParser(description="Register a new face")
    parser.add_argument("name", help="Name of the person")
    parser.add_argument("--image", "-i", help="Path to face image (uses camera if not provided)")
    args = parser.parse_args()

    face_db.init_db()

    if args.image:
        register_from_image(args.image, args.name)
    else:
        register_from_camera(args.name)


if __name__ == "__main__":
    main()
