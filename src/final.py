from flatten_pdf import flatten_pdf
from move_to_reports import move_to_reports_folder

# Reviewer-filled PDF
input_pdf = "reports/en/1.pdf"

# Locked PDF (temporary location)
locked_pdf = "reports/en/1_final_locked.pdf"

# FINAL human decision
final_decision = "GOOD"
# "GOOD" | "NOT_GOOD" | "NOT_RELEVANT"

# Step 1: Lock / flatten
flatten_pdf(input_pdf, locked_pdf)

# Step 2: Move into existing reports structure
final_path = move_to_reports_folder(locked_pdf, final_decision)

print("✅ Final locked report stored at:")
print(final_path)
