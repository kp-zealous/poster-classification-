import os
import shutil
from pypdf import PdfReader


DECISION_TO_FOLDER = {
    "GOOD": "reports/good",
    "NOT_GOOD": "reports/not_good",
    "NOT_RELEVANT": "reports/not_relevant",
}


def get_final_decision(pdf_path):
    """
    Reads the reviewer decision from the PDF form.
    Returns: GOOD | NOT_GOOD | NOT_RELEVANT | None
    """

    reader = PdfReader(pdf_path)

    if not reader.get_fields():
        return None

    fields = reader.get_fields()

    decision_field = fields.get("final_decision")
    if not decision_field:
        return None

    return decision_field.get("/V")


def classify_and_move(pdf_path):
    """
    Classify PDF based on reviewer decision
    """

    decision = get_final_decision(pdf_path)

    if decision in DECISION_TO_FOLDER:
        target_dir = DECISION_TO_FOLDER[decision]
    else:
        target_dir = "reports/human_check"

    os.makedirs(target_dir, exist_ok=True)

    dest_path = os.path.join(target_dir, os.path.basename(pdf_path))
    shutil.move(pdf_path, dest_path)

    print(f"📂 Moved to: {dest_path}")
    return dest_path, decision
