import io
import fitz # PyMuPDF
from PIL import Image
from src.extraction.ocr_engine import OCREngine

class PDFExtractor:
    def __init__(self):
        self.ocr_engine = OCREngine()

    def extract(self, file_path: str) -> list[dict]:
        """
        Extracts content from a PDF file page by page.
        Returns a list of dicts:
        [
            {
                "page": int,
                "text": str,
                "tables": list[list[str]],
                "ocr_used": bool,
                "ocr_confidence": float
            }
        ]
        """
        doc = fitz.open(file_path)
        pages_content = []

        for page_idx in range(len(doc)):
            page = doc[page_idx]
            page_num = page_idx + 1

            # 1. Try native text extraction
            text = page.get_text("text").strip()
            tables_data = []

            # 2. Extract tables if available
            try:
                tabs = page.find_tables()
                for tab in tabs:
                    tables_data.append(tab.extract())
            except Exception:
                pass

            ocr_used = False
            ocr_conf = 1.0

            # 3. If page text is very sparse (e.g. scanned image), try OCR
            if len(text) < 40:
                pix = page.get_pixmap(dpi=150)
                img = Image.open(io.BytesIO(pix.tobytes("png")))
                ocr_text, conf = self.ocr_engine.extract_text_from_image(img)
                if ocr_text:
                    text = ocr_text
                    ocr_used = True
                    ocr_conf = conf

            pages_content.append({
                "page": page_num,
                "text": text,
                "tables": tables_data,
                "ocr_used": ocr_used,
                "ocr_confidence": ocr_conf
            })

        doc.close()
        return pages_content
