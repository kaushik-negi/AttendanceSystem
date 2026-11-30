from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
detector = cv2.FaceDetectorYN.create(
    str(ROOT / "models/face_detection_yunet_2023mar.onnx"), "", (640, 480), 0.85
)
recognizer = cv2.FaceRecognizerSF.create(
    str(ROOT / "models/face_recognition_sface_2021dec.onnx"), ""
)
MATCH_THRESHOLD = 0.40


def read_photo(photo):
    if not photo:
        raise ValueError("Capture a photo first.")

    contents = photo.read()
    if not contents:
        raise ValueError("Capture a photo first.")

    image = cv2.imdecode(np.frombuffer(contents, np.uint8), cv2.IMREAD_COLOR)
    if image is None or max(image.shape[:2]) > 1600:
        raise ValueError("The photo could not be read. Please retake it.")

    return image


def find_face(image):
    height, width = image.shape[:2]
    detector.setInputSize((width, height))
    _, faces = detector.detect(image)

    if faces is None:
        raise ValueError("No face detected. Move into the light and retake.")
    if len(faces) != 1:
        raise ValueError("Keep only one face in the photo and retake.")

    face = faces[0]
    box = face[:4].astype(int).tolist()
    aligned = recognizer.alignCrop(image, face)
    features = recognizer.feature(aligned)
    return box, features


def find_match(query, students, photos):
    best_student = None
    best_score = MATCH_THRESHOLD

    for student in students:
        image = cv2.imread(str(photos / f'{student["roll"]}.jpg'))
        if image is None:
            continue

        try:
            _, reference = find_face(image)
        except ValueError:
            continue

        score = recognizer.match(query, reference, cv2.FaceRecognizerSF_FR_COSINE)
        if score >= best_score and (best_student is None or score > best_score):
            best_score = score
            best_student = student

    return best_student