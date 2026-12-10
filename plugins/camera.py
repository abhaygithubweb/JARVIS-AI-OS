"""
JARVIS v10 - Webcam Capture Plugin
"""
from datetime import datetime
from pathlib import Path
import time

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False


def take_photo():
    if not CV2_AVAILABLE:
        return "OpenCV is not installed. Run: pip install opencv-python"

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return "Sorry sir, I could not access the webcam."

    # Warm up camera sensor briefly so image isn't dark
    time.sleep(0.5)
    for _ in range(5):
        cap.read()

    ret, frame = cap.read()
    cap.release()

    if not ret or frame is None:
        return "Failed to capture image from camera."

    save_dir = Path("data/photos")
    save_dir.mkdir(parents=True, exist_ok=True)

    filename = datetime.now().strftime("photo_%Y%m%d_%H%M%S.jpg")
    filepath = save_dir / filename
    cv2.imwrite(str(filepath), frame)

    return f"Photo captured and saved as {filename}."


def register(router):
    router.register("take photo", take_photo)
    router.register("take a photo", take_photo)
    router.register("capture photo", take_photo)
    router.register("click photo", take_photo)
    router.register("open camera", take_photo)
