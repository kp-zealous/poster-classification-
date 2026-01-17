# move_to_reports.py
import os
import shutil

REPORTS_BASE = "reports"

DECISION_TO_FOLDER = {
    "GOOD": "good",
    "NOT_GOOD": "not_good",
    "NOT_RELEVANT": "not_relevant",
}

def move_to_reports_folder(locked_pdf_path, decision):
    if decision not in DECISION_TO_FOLDER:
        raise ValueError(f"Invalid decision: {decision}")

    target_folder = DECISION_TO_FOLDER[decision]
    target_dir = os.path.join(REPORTS_BASE, target_folder)
    os.makedirs(target_dir, exist_ok=True)

    filename = os.path.basename(locked_pdf_path)
    destination = os.path.join(target_dir, filename)

    shutil.move(locked_pdf_path, destination)

    return destination
