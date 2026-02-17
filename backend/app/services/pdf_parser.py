from pypdf import PdfReader

def extract_text_from_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)

    all_text = []

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:  # handles None
            all_text.append(page_text)

    return "\n".join(all_text)
