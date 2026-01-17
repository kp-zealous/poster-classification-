import pytesseract

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

from PIL import Image
import cv2
import numpy as np

def extract_text(image_path):
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.threshold(gray, 0, 255,
                          cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

    pil_img = Image.fromarray(gray)

    text = pytesseract.image_to_string(
        pil_img,
        lang="jpn+eng",
        config="--oem 3 --psm 6"
    )

    return text.strip()
