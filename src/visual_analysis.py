import cv2
import numpy as np

def analyze_visuals(image_path):
    img = cv2.imread(image_path)

    if img is None:
        return {"error": "Image could not be loaded"}

    h, w, _ = img.shape

    # Convert to HSV for perceptual metrics
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    brightness = float(hsv[:, :, 2].mean())
    saturation = float(hsv[:, :, 1].mean())

    risk_flags = []

    if brightness > 210:
        risk_flags.append({
            "type": "visual_stimulation",
            "severity": "medium",
            "message": "High overall brightness may visually stimulate gambling impulse"
        })

    if saturation > 150:
        risk_flags.append({
            "type": "visual_stimulation",
            "severity": "medium",
            "message": "High color saturation may exaggerate excitement"
        })

    return {
        "resolution": f"{w}x{h}",
        "brightness": round(brightness, 2),
        "saturation": round(saturation, 2),
        "risk_flags": risk_flags
    }
