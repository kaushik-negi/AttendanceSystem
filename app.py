from datetime import datetime
import re
from threading import Lock
from uuid import uuid4

from flask import Flask, jsonify, render_template, request

from face_recognition import find_face, find_match, read_photo
from storage import ATTENDANCE, PHOTOS, STUDENTS, add_row, read_rows, save_photo

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
lock = Lock()
pending = {}


@app.get("/")
def index():
    with lock:
        rows = read_rows(ATTENDANCE)
    return render_template("index.html", records=list(reversed(rows)))


@app.post("/register")
def register():
    roll = request.form.get("roll", "").strip().upper()
    name = request.form.get("name", "").strip()

    if not re.fullmatch(r"[A-Z0-9][A-Z0-9-]{0,24}", roll):
        return jsonify(message="Enter a valid roll number."), 400
    if not re.fullmatch(r"[^\W\d_][^\d\r\n]{0,59}", name):
        return jsonify(message="Enter a valid student name."), 400

    photo_path = PHOTOS / f"{roll}.jpg"

    with lock:
        if any(row["roll"] == roll for row in read_rows(STUDENTS)):
            return jsonify(message="That roll number is already registered."), 409

        try:
            image = read_photo(request.files.get("photo"))
            find_face(image)
        except ValueError as error:
            return jsonify(message=str(error)), 400

        if not save_photo(photo_path, image):
            return jsonify(message="Could not save the registration photo."), 500

        add_row(STUDENTS, ("roll", "name"), {"roll": roll, "name": name})

    return jsonify(message=f"{name} is registered.")


@app.post("/match")
def match():
    now = datetime.now()

    with lock:
        # Remove old suggestions. A student has two minutes to confirm.
        for token, (_, created) in list(pending.items()):
            if (now - created).total_seconds() > 120:
                del pending[token]

        try:
            image = read_photo(request.files.get("photo"))
            box, query = find_face(image)
        except ValueError as error:
            return jsonify(message=str(error)), 400

        students = read_rows(STUDENTS)
        if not students:
            return jsonify(message="Register a student first.")

        best_student = find_match(query, students, PHOTOS)
        if best_student is None:
            return jsonify(message="Unknown face. Please retake the photo.", box=box)

        # The browser sends this token back when the student clicks Confirm.
        token = uuid4().hex
        pending[token] = (best_student, now)

    return jsonify(box=box, token=token, **best_student)


@app.post("/confirm")
def confirm():
    token = request.form.get("token", "")

    with lock:
        match_result = pending.pop(token, None)
        now = datetime.now()
        if match_result is None or (now - match_result[1]).total_seconds() > 120:
            return jsonify(message="This match expired. Capture a new photo."), 400

        student = match_result[0]
        date = now.date().isoformat()

        for row in read_rows(ATTENDANCE):
            if row["roll"] == student["roll"] and row["date"] == date:
                return jsonify(message="Already marked today.")

        row = {**student, "date": date, "time": now.strftime("%H:%M:%S")}
        add_row(ATTENDANCE, ("roll", "name", "date", "time"), row)

    return jsonify(message="Attendance marked.", record=row)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)