import time

from django.conf import settings
from django.core.management.base import BaseCommand

from accounts import face


def open_camera(cv2, index):
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW) if hasattr(cv2, "CAP_DSHOW") else cv2.VideoCapture(index)
    if not cap.isOpened():
        cap.release()
        cap = cv2.VideoCapture(index)
    return cap


def describe(cv2, frame):
    """(brightness 0-255, colourfulness). Infrared cameras look dark and grey."""
    b, g, r = [float(frame[:, :, i].mean()) for i in range(3)]
    return (b + g + r) / 3, abs(b - g) + abs(g - r)


class Command(BaseCommand):
    help = "Checks the face-recognition setup. Add --webcam to try your camera and see the numbers."

    def add_arguments(self, parser):
        parser.add_argument("--webcam", action="store_true", help="capture from the webcam")
        parser.add_argument("--camera", type=int, default=None, help="camera number (default: pick automatically)")

    def pick_camera(self, cv2, wanted):
        out = self.stdout.write
        candidates = [wanted] if wanted is not None else [0, 1, 2, 3]
        best = None
        for i in candidates:
            cap = open_camera(cv2, i)
            if not cap.isOpened():
                out(f"camera {i}: not available")
                continue
            for _ in range(20):  # let the exposure settle
                cap.read()
            ok, frame = cap.read()
            cap.release()
            if not ok:
                out(f"camera {i}: opened but gave no picture")
                continue
            bright, colour = describe(cv2, frame)
            grey = colour < 3
            out(f"camera {i}: {frame.shape[1]}x{frame.shape[0]}, brightness {bright:.0f}/255"
                + ("  (grey and dark: probably an infrared camera)" if grey else ""))
            score = bright + (0 if grey else 200)  # prefer normal colour cameras
            if best is None or score > best[0]:
                best = (score, i)
        return best[1] if best else None

    def handle(self, *args, **options):
        out = self.stdout.write
        try:
            import cv2
            import numpy  # noqa: F401
        except ImportError as e:
            out(self.style.ERROR(f"FAIL  OpenCV/numpy not installed: {e}"))
            return
        out(f"OpenCV {cv2.__version__}: detector={hasattr(cv2, 'FaceDetectorYN')} "
            f"recognizer={hasattr(cv2, 'FaceRecognizerSF')}")
        for name in (face.DETECTOR_FILE, face.RECOGNIZER_FILE):
            p = settings.FACE_MODEL_DIR / name
            size = p.stat().st_size if p.exists() else 0
            out((self.style.SUCCESS("OK    ") if size > 100_000 else self.style.ERROR("FAIL  ")) + f"{name}: {size:,} bytes")
        try:
            face._load_engine()
            out(self.style.SUCCESS("OK    models load"))
        except Exception as e:  # noqa: BLE001
            out(self.style.ERROR(f"FAIL  models do not load: {e}"))
            return
        if not options["webcam"]:
            out("Setup looks good. Run again with --webcam to test your camera.")
            return

        out("\nLooking for cameras...")
        index = self.pick_camera(cv2, options["camera"])
        if index is None:
            out(self.style.ERROR("FAIL  no working camera. Close Teams/Zoom/browser tabs using it, and check "
                                 "Windows Settings > Privacy & security > Camera."))
            return
        out(f"Using camera {index}.")
        cap = open_camera(cv2, index)
        low = cv2.FaceDetectorYN.create(str(settings.FACE_MODEL_DIR / face.DETECTOR_FILE), "", (320, 320), 0.3, 0.3, 5000)

        samples = {}
        steps = [("front", "Look STRAIGHT at the camera"),
                 ("left", "Turn your head to YOUR LEFT"),
                 ("right", "Turn your head to YOUR RIGHT")]
        for key, prompt in steps:
            out(f"\n{prompt} - capturing in 4 seconds...")
            end = time.time() + 4
            while time.time() < end:
                cap.read()
            ok, frame = cap.read()
            if not ok:
                out(self.style.ERROR("FAIL  no frame from the camera"))
                continue
            bright, _ = describe(cv2, frame)
            filename = f"face_debug_{key}.jpg"
            cv2.imwrite(filename, frame)
            out(f"  saved {filename}  (brightness {bright:.0f}/255)")
            h, w = frame.shape[:2]
            low.setInputSize((w, h))
            _, found = low.detect(frame)
            if found is None or len(found) == 0:
                out("  detector: no face at all, even at low confidence")
            else:
                out(f"  detector: {len(found)} face(s), best confidence {float(found[:, -1].max()):.2f}, "
                    f"width {float(found[0][2]):.0f}px (needs confidence 0.90 and width {face.MIN_FACE_PIXELS}px)")
            try:
                s = face.analyze_frame(cv2.imencode(".jpg", frame)[1].tobytes())
                samples[key] = s
                out(self.style.SUCCESS(f"  OK    head turn (yaw) = {s.yaw:+.2f}"))
            except face.FaceError as e:
                out(self.style.WARNING(f"  {e}"))
        cap.release()
        if "front" in samples:
            for k in ("left", "right"):
                if k in samples:
                    sim = face.cosine(samples["front"].embedding, samples[k].embedding)
                    out(f"  similarity front vs {k}: {sim:.2f} (needs >= {settings.FACE_CONSISTENCY_THRESHOLD})")
        out("\nGuide: front yaw within +-"
            f"{settings.FACE_FRONT_MAX_YAW}; LEFT >= +{settings.FACE_TURN_MIN_YAW}; RIGHT <= -{settings.FACE_TURN_MIN_YAW}.")
        out("Open the face_debug_*.jpg files in the backend folder to see what the camera saw.")