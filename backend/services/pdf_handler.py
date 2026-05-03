import fitz  # PyMuPDF
import io
from PIL import Image

class PDFHandler:
    """
    Handles extraction of text from PDF files.
    Ensures data stays local for privacy until ready for AI classification.
    """

    @staticmethod
    def extract_text(file_bytes: bytes) -> str:
        """
        Extracts raw text from a PDF file provided as bytes.
        """
        text_output = ""
        try:
            # Open the PDF from memory
            with fitz.open(stream=file_bytes, filetype="pdf") as doc:
                for page in doc:
                    text_output += page.get_text("text") + "\n"
            
            # If no text was found, the PDF might be a scanned image
            if not text_output.strip():
                return "ERROR: No text found. PDF might be a scanned image."
            
            return text_output

        except Exception as e:
            return f"ERROR: Failed to process PDF: {str(e)}"

    @staticmethod
    def extract_from_image(image_bytes: bytes) -> str:
        """
        Placeholder for OCR logic (e.g., Tesseract) if the user uploads an image.
        """
        # We will implement this if you need to handle JPG/PNG uploads
        return "Image OCR capability coming in next iteration."