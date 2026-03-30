import fitz
import os

pdf_dir = r"d:\PROJECTS\CereBro\pdf's to follow"

for fname in os.listdir(pdf_dir):
    if fname.endswith('.pdf'):
        full_path = os.path.join(pdf_dir, fname)
        output_path = os.path.join(pdf_dir, fname.replace('.pdf', '.txt'))
        doc = fitz.open(full_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"Extracted: {fname} -> {os.path.basename(output_path)}")
