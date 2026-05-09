import pdfplumber

def extract(pdf_path, output):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += (page.extract_text() or "") + "\n"

    with open(output, "w", encoding="utf-8") as f:
        f.write(text)

extract("books/Numerology-Cheiro.pdf", "book1.txt")
extract("books/toaz.info-science-of-fortune-pr_3fe33f53b8eaa6189bc8f333d3b82430.pdf", "book2.txt")