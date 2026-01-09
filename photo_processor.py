import cv2
import mediapipe as mp
import numpy as np
from PIL import Image
from rembg import remove

mp_face = mp.solutions.face_detection.FaceDetection(
    model_selection=1, min_detection_confidence=0.7
)

DPI = 300

def cm_to_px(cm):
    return int((cm / 2.54) * DPI)

def process_photo(image_file, width_cm, height_cm):
    img = Image.open(image_file).convert("RGB")
    img_np = np.array(img)
    h, w, _ = img_np.shape

    results = mp_face.process(img_np)

    if not results.detections:
        raise Exception("No face detected")

    box = results.detections[0].location_data.relative_bounding_box

    x1 = int(box.xmin * w)
    y1 = int(box.ymin * h)
    x2 = int((box.xmin + box.width) * w)
    y2 = int((box.ymin + box.height) * h)

    # Expand crop (head + shoulders)
    face_w = x2 - x1
    face_h = y2 - y1

    y1 = max(0, y1 - int(face_h * 0.4))
    y2 = min(h, y2 + int(face_h * 0.6))
    x1 = max(0, x1 - int(face_w * 0.2))
    x2 = min(w, x2 + int(face_w * 0.2))

    person = img.crop((x1, y1, x2, y2))

    # Remove background
    person_nobg = remove(person)

    target_w = cm_to_px(width_cm)
    target_h = cm_to_px(height_cm)

    canvas = Image.new("RGB", (target_w, target_h), (255, 255, 255))

    # Resize person to ~75% of height
    scale = int(target_h * 0.75)
    ratio = person_nobg.width / person_nobg.height
    new_w = int(scale * ratio)
    person_resized = person_nobg.resize((new_w, scale))

    x_offset = (target_w - new_w) // 2
    y_offset = int(target_h * 0.12)

    canvas.paste(person_resized, (x_offset, y_offset), person_resized)

    return canvas
