# Face Recognition–Based Attendance


## Run on Windows

1. Extract the ZIP. Open PowerShell in the Face-Attendance folder.
2. Use Python 3.11 or 3.12 and run:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe app.py
   ```
3. Open http://127.0.0.1:5000 in Chrome or Edge and allow camera access.
   On macOS or Linux, run `python3 -m venv .venv` and use `.venv/bin/python`
   for the install and start commands.

## Demonstration

- Choose **Register student**, enter a name and roll number, and capture one clear photo.
- Choose **Mark attendance**, open the camera, then click **Capture & check**.
- Check the name and roll number on the captured frame. Click **✓ Confirm** to save, or **Retake** if the match is wrong.
- Repeat the check-in to show **Already marked today**. Try with a volunteer who has not registered to demonstrate **Unknown face**.

## Code and files

- `app.py` handles registration, face matching, confirmation and CSV records.
- `templates/index.html` contains the page. `static/camera.js` controls the webcam and draws the box. `static/style.css` sets the layout and colors.
- `models/` holds the pretrained YuNet detector and SFace matcher from [OpenCV Zoo](https://github.com/opencv/opencv_zoo).
- `data/` is created when the app starts. It keeps registration photos and CSV records locally. Attendance photos are processed in memory.

YuNet finds and locates the face. SFace converts the face into a numeric representation. The app compares it with registration photos and suggests the closest match above its similarity threshold. Confirmation is required before writing a record.

This is a local classroom prototype. Use consenting volunteers, keep the data folder private, and remove demonstration photos and records when finished. A clear printed photo can still match because the prototype has no liveness check. Use Retake whenever the suggestion is wrong.
