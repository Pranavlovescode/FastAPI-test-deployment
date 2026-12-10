# pip install python-docx PyPDF2

from docx import Document
from PyPDF2 import PdfReader


def read_txt(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def read_docx(file_path):
    doc = Document(file_path)
    return "\n".join(paragraph.text for paragraph in doc.paragraphs)


def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text


# Example Usage
file_path = input("Enter file path: ")

if file_path.endswith(".txt"):
    text = read_txt(file_path)
    with open("output_txt.txt", "w", encoding="utf-8") as file:
        file.write(text)

elif file_path.endswith(".docx"):
    text = read_docx(file_path)
    with open("output_docx.txt", "w", encoding="utf-8") as file:
        file.write(text)

elif file_path.endswith(".pdf"):
    text = read_pdf(file_path)
    with open("output_pdf.txt", "w", encoding="utf-8") as file:
        file.write(text)

else:
    text = "Unsupported file type"

print("File written successfully")