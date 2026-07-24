import os
from typing import Tuple

import pdfplumber


class PDFService:
    @staticmethod
    def extract_text(file_storage) -> Tuple[bool, str, str]:
        try:
            if not file_storage or not getattr(file_storage, "filename", None):
                return False, "", "No file was uploaded."

            if not file_storage.filename.lower().endswith(".pdf"):
                return False, "", "Please upload a valid PDF file."

            temp_path = os.path.join("uploads", f"temp_{file_storage.filename}")
            os.makedirs("uploads", exist_ok=True)
            file_storage.save(temp_path)

            text_chunks = []
            with pdfplumber.open(temp_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text() or ""
                    text_chunks.append(page_text)

            text = "\n\n".join(text_chunks).strip()
            if not text:
                return False, "", "The uploaded PDF could not be read. Please try another file."

            os.remove(temp_path)
            return True, text, ""
        except Exception as exc:
            return False, "", f"Failed to extract resume text: {exc}"
