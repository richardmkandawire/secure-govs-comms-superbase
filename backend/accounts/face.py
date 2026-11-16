"""Face enrollment and verification.

Only analyze_frame() touches OpenCV. Everything else (liveness prompt, consistency
checks, matching, encryption) is plain Python, so it can be tested without a camera.

Stored data: encrypted numeric face templates (128 numbers per frame). Photos are
analysed in memory and never written to disk or the database.
"""
import base64
import binascii
import json
import math
import secrets
import time
from dataclasses import dataclass

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings

DETECTOR_FILE = "face_detection_yunet_2023mar.onnx"
RECOGNIZER_FILE = "face_recognition_sface_2021dec.onnx"
MIN_FRAMES, MAX_FRAMES = 3, 8
MAX_FRAME_BYTES = 600_000
MIN_FACE_PIXELS = 80
CHALLENGE_KEY = "face_challenge"
CHALLENGE_SECONDS = 90


class FaceError(Exception):
    """A problem the user can fix; the message is safe to show them."""


@dataclass
class FaceSample:
    embedding: list  # 128 numbers, length 1
    yaw: float       # >0: turned toward the person's own left; <0: toward their right


# ---------------------------------------------------------------- OpenCV part
_engine = {}


def _load_engine():
    if not _engine:
        import cv2

        folder = settings.FACE_MODEL_DIR
        det, rec = folder / DETECTOR_FILE, folder / RECOGNIZER_FILE
        for path in (det, rec):
            if not path.exists():
                raise RuntimeError(f"Face model missing: {path}")
        _engine["detector"] = cv2.FaceDetectorYN.create(str(det), "", (320, 320), 0.9, 0.3, 5000)
        _engine["recognizer"] = cv2.FaceRecognizerSF.create(str(rec), "")
    return _engine["detector"], _engine["recognizer"]


def analyze_frame(data: bytes) -> FaceSample:
    """One JPEG/PNG frame in, one face template + head turn out."""
    import cv2
    import numpy as np

    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise FaceError("One of the pictures could not be read.")
    h, w = img.shape[:2]
    if max(h, w) > 1280:
        scale = 1280 / max(h, w)
        img = cv2.resize(img, (int(w * scale), int(h * scale)))
        h, w = img.shape[:2]

    detector, recognizer = _load_engine()
    detector.setInputSize((w, h))
    _, faces = detector.detect(img)
    if faces is None or len(faces) == 0:
        raise FaceError("No face was found. Make sure your face is well lit and in view.")
    if len(faces) > 1:
        raise FaceError("More than one face is in view. Only you should be in the picture.")
    face = faces[0]
    if face[2] < MIN_FACE_PIXELS:
        raise FaceError("Your face is too small. Move closer to the camera.")

    aligned = recognizer.alignCrop(img, face)
    feature = recognizer.feature(aligned).flatten()
    norm = float(np.linalg.norm(feature)) or 1.0
    embedding = [float(x) / norm for x in feature]

    landmarks = face[4:14].reshape(5, 2)  # right eye, left eye, nose, mouth corners
    right_eye, left_eye, nose = landmarks[0], landmarks[1], landmarks[2]
    eye_distance = float(left_eye[0] - right_eye[0]) or 1.0
    yaw = float((nose[0] - (right_eye[0] + left_eye[0]) / 2) / eye_distance)
    return FaceSample(embedding=embedding, yaw=yaw)


# ------------------------------------------------------------ pure-Python part
def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def decode_frames(raw):
    if not isinstance(raw, list) or not (MIN_FRAMES <= len(raw) <= MAX_FRAMES):
        raise FaceError(f"Send between {MIN_FRAMES} and {MAX_FRAMES} pictures.")
    frames = []
    for item in raw:
        if not isinstance(item, str):
            raise FaceError("Invalid picture data.")
        if item.startswith("data:"):
            item = item.split(",", 1)[-1]
        try:
            data = base64.b64decode(item, validate=True)
        except (binascii.Error, ValueError):
            raise FaceError("Invalid picture data.")
        if not data or len(data) > MAX_FRAME_BYTES:
            raise FaceError("A picture is empty or too large.")
        frames.append(data)
    return frames


def new_challenge(session):
    direction = secrets.choice(("left", "right"))
    session[CHALLENGE_KEY] = {"dir": direction, "exp": time.time() + CHALLENGE_SECONDS}
    return direction


def pop_challenge(session):
    """Single use: a prompt can only be answered once, within 90 seconds."""
    c = session.pop(CHALLENGE_KEY, None)
    if not c or c.get("exp", 0) < time.time():
        return None
    return c["dir"]


def check_liveness(samples, direction):
    """Needs a straight-on frame AND a frame turned the requested way, by the same person.
    A still photo cannot do this. (A replayed video of the right direction could, which is
    why the password stays the first barrier.)"""
    front = [s for s in samples if abs(s.yaw) <= settings.FACE_FRONT_MAX_YAW]
    turn_min = settings.FACE_TURN_MIN_YAW
    turned = [s for s in samples if (s.yaw >= turn_min if direction == "left" else s.yaw <= -turn_min)]
    if not front:
        raise FaceError("Please look straight at the camera for part of the capture.")
    if not turned:
        raise FaceError(f"Please turn your head to your {direction} when prompted.")
    for s in samples:
        if cosine(s.embedding, front[0].embedding) < settings.FACE_CONSISTENCY_THRESHOLD:
            raise FaceError("The same person must stay in view for the whole capture.")
    return front, turned


def enroll_embeddings(samples, direction):
    front, _ = check_liveness(samples, direction)
    return [s.embedding for s in front][:5]


def verify_samples(samples, direction, stored):
    """Returns (matched, best_score)."""
    front, turned = check_liveness(samples, direction)
    best = max(cosine(f.embedding, t) for f in front for t in stored)
    others_ok = all(
        max(cosine(s.embedding, t) for t in stored) >= settings.FACE_CONSISTENCY_THRESHOLD
        for s in turned
    )
    return (best >= settings.FACE_MATCH_THRESHOLD and others_ok), best


def _fernet():
    return Fernet(settings.FACE_ENCRYPTION_KEY.encode())


def encrypt_templates(embeddings):
    return _fernet().encrypt(json.dumps(embeddings).encode())


def decrypt_templates(blob):
    try:
        return json.loads(_fernet().decrypt(bytes(blob)))
    except (InvalidToken, ValueError):
        raise FaceError("Stored face data could not be read. Ask an administrator to reset it.")