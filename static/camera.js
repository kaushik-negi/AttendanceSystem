  const byId = (id) => document.getElementById(id);
const video = byId("video");
const photo = byId("photo");
const capture = byId("capture");
const confirm = byId("confirm");
const retake = byId("retake");
const form = byId("student");
const status = byId("status");
const label = byId("match-label");
let mode = "attendance";
let stream = null;
let token = "";

function stopCamera() {
  if (stream) stream.getTracks().forEach((track) => track.stop());
  stream = null;
  video.srcObject = null;
  video.hidden = true;
}

function resetPreview() {
  stopCamera();
  token = "";
  photo.hidden = true;
  label.hidden = true;
  confirm.hidden = true;
  retake.hidden = true;
  byId("placeholder").hidden = false;
  capture.hidden = false;
  capture.textContent = "Open camera";
}

function setMode(nextMode) {
  resetPreview();
  mode = nextMode;
  const registering = mode === "register";
  form.hidden = !registering;
  byId("register").setAttribute("aria-pressed", registering);
  byId("attendance").setAttribute("aria-pressed", !registering);
  byId("mode-title").textContent = registering ? "Register student" : "Mark attendance";
  byId("instructions").textContent = registering
    ? "Enter the student’s name and roll number, then take one clear photo."
    : "Face the camera and check the suggested roll number before confirming.";
  status.textContent = "";
}

function setBusy(busy) {
  [capture, confirm, retake, byId("attendance"), byId("register")]
    .forEach((button) => { button.disabled = busy; });
}

async function openCamera() {
  resetPreview();
  status.textContent = "";
  if (!navigator.mediaDevices?.getUserMedia) {
    throw new Error("Open this app at http://127.0.0.1:5000 to use the camera.");
  }
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: { width: { ideal: 640 }, height: { ideal: 480 } }, audio: false
    });
    video.srcObject = stream;
    await video.play();
  } catch {
    resetPreview();
    throw new Error("Camera unavailable. Allow camera access and close other apps using it.");
  }
  byId("placeholder").hidden = true;
  video.hidden = false;
  capture.textContent = mode === "register" ? "Capture & register" : "Capture & check";
}

async function send(url, fields) {
  const response = await fetch(url, { method: "POST", body: fields });
  const body = await response.json();
  if (!response.ok) throw new Error(body.message);
  return body;
}

function drawBox(box, matched) {
  const context = photo.getContext("2d");
  context.lineWidth = 4;
  context.strokeStyle = matched ? "#43ae65" : "#d9a547";
  context.strokeRect(...box);
}

async function capturePhoto() {
  if (mode === "register" && !form.reportValidity()) return;
  if (!video.videoWidth) throw new Error("The camera is starting. Try again in a moment.");
  const scale = Math.min(1, 800 / Math.max(video.videoWidth, video.videoHeight));
  photo.width = Math.round(video.videoWidth * scale);
  photo.height = Math.round(video.videoHeight * scale);
  photo.getContext("2d").drawImage(video, 0, 0, photo.width, photo.height);
  stopCamera();
  photo.hidden = false;
  capture.hidden = true;
  retake.hidden = false;
  status.textContent = "Checking photo…";
  const image = await new Promise((resolve) => photo.toBlob(resolve, "image/jpeg", 0.9));
  const fields = mode === "register" ? new FormData(form) : new FormData();
  fields.append("photo", image, "capture.jpg");
  const result = await send(mode === "register" ? "/register" : "/match", fields);
  status.textContent = result.message || "Check the name and roll number before confirming.";
  if (result.box) drawBox(result.box, Boolean(result.token));
  if (result.token) {
    token = result.token;
    label.textContent = `Possible match: ${result.name} · ${result.roll}`;
    label.hidden = false;
    confirm.hidden = false;
  }
  if (mode === "register") {
    form.reset();
    resetPreview();
  }
}

function showRecord(record) {
  byId("empty")?.remove();
  const row = byId("records").insertRow(0);
  [record.name, record.roll, record.date, record.time]
    .forEach((value) => { row.insertCell().textContent = value; });
}

async function confirmMatch() {
  const fields = new FormData();
  fields.append("token", token);
  token = "";
  confirm.hidden = true;
  const result = await send("/confirm", fields);
  status.textContent = result.message;
  if (result.record) showRecord(result.record);
}

async function run(action) {
  setBusy(true);
  try {
    await action();
  } catch (error) {
    status.textContent = error.message;
  } finally {
    setBusy(false);
  }
}

byId("attendance").onclick = () => setMode("attendance");
byId("register").onclick = () => run(async () => {
  setMode("register");
  await openCamera();
});
form.onsubmit = (event) => event.preventDefault();
capture.onclick = () => run(stream ? capturePhoto : openCamera);
retake.onclick = () => run(openCamera);
confirm.onclick = () => run(confirmMatch);
window.addEventListener("pagehide", stopCamera);
