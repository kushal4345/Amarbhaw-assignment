import logging
from PIL import Image

logger = logging.getLogger(__name__)

class OCREngine:
    def __init__(self):
        self.tesseract_available = False
        try:
            import pytesseract
            self.pytesseract = pytesseract
            # Test if tesseract executable is callable
            try:
                # Basic quick check
                pytesseract.get_tesseract_version()
                self.tesseract_available = True
                logger.info("Tesseract OCR is available and initialized.")
            except Exception:
                logger.warning("Tesseract binary not found in PATH. OCR fallback in mock/soft mode.")
        except ImportError:
            logger.warning("pytesseract package not installed.")

    def extract_text_from_image(self, image: Image.Image) -> tuple[str, float]:
        """
        Extracts text from a PIL Image.
        Returns: (extracted_text, confidence_score)
        """
        if not self.tesseract_available:
            return "", 0.0

        try:
            data = self.pytesseract.image_to_data(image, output_type=self.pytesseract.Output.DICT)
            n_boxes = len(data['text'])
            confidences = []
            words = []
            for i in range(n_boxes):
                text = data['text'][i].strip()
                conf = float(data['conf'][i])
                if text and conf > 0:
                    words.append(text)
                    confidences.append(conf)

            full_text = " ".join(words)
            avg_conf = (sum(confidences) / len(confidences) / 100.0) if confidences else 0.0
            return full_text, avg_conf
        except Exception as e:
            logger.error(f"Error performing OCR: {e}")
            return "", 0.0
