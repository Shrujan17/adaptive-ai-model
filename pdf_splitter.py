import PyPDF2

def extract_chapters(pdf_path, max_pages=3):
    reader = PyPDF2.PdfReader(open(pdf_path, "rb"))
    chapters = []

    for i in range(min(len(reader.pages), max_pages)):
        text = reader.pages[i].extract_text()
        chapters.append((f"Chapter {i+1}", text[:2000]))

    return chapters
