from pypdf import PdfReader


def extract_text_from_pdf(file_path):
    """
    Extracts text from a PDF file and returns it as a string.
    """
    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text