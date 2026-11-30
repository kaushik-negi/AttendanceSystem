import csv
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PHOTOS = DATA / "registered_faces"
STUDENTS = DATA / "students.csv"
ATTENDANCE = DATA / "attendance.csv"
PHOTOS.mkdir(parents=True, exist_ok=True)


def read_rows(path):
    if not path.exists():
        return []

    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def add_row(path, fields, row):
    needs_header = not path.exists() or path.stat().st_size == 0

    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        if needs_header:
            writer.writeheader()
        writer.writerow(row)


def save_photo(path, image):
    return cv2.imwrite(str(path), image)