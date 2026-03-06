import os
from pypdf import PdfReader
from docx import Document
import pandas as pd
from PIL import Image
import pytesseract

# Set poppler path for pdf2image on Windows
POPPLER_PATH = r"C:\Program Files\poppler-25.12.0\Library\bin"


def process_file(file_path: str) -> str:
    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return extract_pdf(file_path)

    elif extension == ".docx":
        return extract_docx(file_path)

    elif extension in [".xlsx", ".xls"]:
        return extract_excel(file_path)

    elif extension in [".png", ".jpg", ".jpeg"]:
        return extract_image(file_path)

    elif extension == ".txt":
        return extract_txt(file_path)

    elif extension == ".csv":
        return extract_csv(file_path)

    else:
        return "Unsupported file type"


def extract_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""

    # Try normal text extraction first
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    # If no text found, try OCR as fallback
    if not text.strip():
        try:
            from pdf2image import convert_from_path
            print("No text found. Running OCR...")
            images = convert_from_path(file_path, poppler_path=POPPLER_PATH)
            for img in images:
                ocr_text = pytesseract.image_to_string(img)
                text += ocr_text + "\n"
        except Exception as e:
            print(f"OCR fallback failed: {e}")
            # Return whatever we have, even if empty

    return text


def extract_docx(file_path):
    doc = Document(file_path)
    # Extract text from paragraphs AND tables for better coverage
    parts = []

    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text)

    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)

    return "\n".join(parts)


def extract_excel(file_path):
    df = pd.read_excel(file_path)
    return df.to_string(index=False)


def extract_image(file_path):
    img = Image.open(file_path)
    return pytesseract.image_to_string(img)


def extract_txt(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def extract_csv(file_path):
    df = pd.read_csv(file_path)
    return df.to_string(index=False)