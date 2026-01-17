from transformers import LayoutLMv3Processor
from PIL import Image

processor = LayoutLMv3Processor.from_pretrained(
    "microsoft/layoutlmv3-base",
    apply_ocr=True
)

def analyze_layout(image_path):
    image = Image.open(image_path).convert("RGB")
    encoding = processor(image, return_tensors="pt")

    boxes = encoding["bbox"][0].tolist()
    words = encoding["input_ids"].shape[1]

    # Normalize layout stats
    avg_height = sum(b[3] - b[1] for b in boxes) / len(boxes)

    top_area = sum(1 for b in boxes if b[1] < 300)
    bottom_area = sum(1 for b in boxes if b[1] > 700)

    return {
        "ocr_tokens": words,
        "avg_text_height": round(avg_height, 2),
        "top_text_ratio": round(top_area / len(boxes), 2),
        "bottom_text_ratio": round(bottom_area / len(boxes), 2),
        "layout_used": True
    }
