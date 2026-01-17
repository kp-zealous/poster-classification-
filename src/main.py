import json
import os
import time

from pdf_export import export_pdf

from ocr import extract_text
from layout_analysis import analyze_layout
from visual_analysis import analyze_visuals
from rule_engine import evaluate_rules
from report_builder import build_analysis

# ----------------------------
# CONFIG
# ----------------------------
IMAGE_PATH = "images/2.jpg"
RULEBOOK_PATH = "rules/pachinko_rulebook.json"

OUTPUT_JSON_DIR = "output_json"
REPORT_EN_DIR = "reports/en"
REPORT_JA_DIR = "reports/ja"

REPORT_ID = "1"

# ----------------------------
# START TIMER
# ----------------------------
start_time = time.time()

# ----------------------------
# LOAD RULEBOOK
# ----------------------------
with open(RULEBOOK_PATH, "r", encoding="utf-8") as f:
    rulebook = json.load(f)

text_rules = rulebook.get("text_rules", [])
risk_config = rulebook.get("risk_scoring", {})
classification_policy = rulebook.get("classification_policy", {})

# ----------------------------
# ANALYSIS PIPELINE
# ----------------------------
print("🔍 Running OCR...")
text = extract_text(IMAGE_PATH)

print("📐 Analyzing layout...")
layout = analyze_layout(IMAGE_PATH)

print("🎨 Analyzing visuals...")
visuals = analyze_visuals(IMAGE_PATH)

print("📜 Evaluating rules...")
score, rule_results = evaluate_rules(
    text=text,
    text_rules=text_rules,
    risk_config=risk_config
)

# ----------------------------
# BUILD REPORT OBJECT
# ----------------------------
report = build_analysis(
    image_path=IMAGE_PATH,
    extracted_text=text,
    layout_result=layout,
    visual_result=visuals,
    rule_results=rule_results,
    score=score,
    classification_policy=classification_policy,
    start_time=start_time
)

# ----------------------------
# SAVE JSON OUTPUT
# ----------------------------
os.makedirs(OUTPUT_JSON_DIR, exist_ok=True)
json_path = os.path.join(OUTPUT_JSON_DIR, f"{REPORT_ID}.json")

with open(json_path, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

# ----------------------------
# EXPORT PDFs (WITH FORM FIELDS)
# ----------------------------
os.makedirs(REPORT_EN_DIR, exist_ok=True)
os.makedirs(REPORT_JA_DIR, exist_ok=True)

pdf_en_path = os.path.join(REPORT_EN_DIR, f"{REPORT_ID}.pdf")
pdf_ja_path = os.path.join(REPORT_JA_DIR, f"{REPORT_ID}.pdf")

export_pdf(report, pdf_en_path)
export_pdf(report, pdf_ja_path)

# ----------------------------
# FINAL LOG
# ----------------------------
elapsed = round(time.time() - start_time, 2)

print("✅ Analysis complete")
print(f"🧮 Score: {score}")
print(f"🏷 Classification: {report['classification']}")
print(f"⏱ Time taken: {elapsed} sec")
print(f"📄 JSON saved to: {json_path}")

print("\n🛑 WAITING FOR HUMAN REVIEW")
print(f"👉 Reviewer must fill: {pdf_en_path}")
print("👉 After review, run: finalize_review.py")
