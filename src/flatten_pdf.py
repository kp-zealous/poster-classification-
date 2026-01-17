from pypdf import PdfReader, PdfWriter


def flatten_pdf(input_pdf_path, output_pdf_path):
    """
    Flattens a PDF by removing all form fields (AcroForm)
    and making field values permanent.
    """

    reader = PdfReader(input_pdf_path)
    writer = PdfWriter()

    # Copy pages
    for page in reader.pages:
        writer.add_page(page)

    # ---- Remove AcroForm (THIS locks the form) ----
    if "/AcroForm" in writer._root_object:
        del writer._root_object["/AcroForm"]

    # Write final locked PDF
    with open(output_pdf_path, "wb") as f:
        writer.write(f)

    print(f"🔒 PDF flattened & locked: {output_pdf_path}")
