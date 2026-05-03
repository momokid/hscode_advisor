import pdfplumber
from PIL import Image
import pytesseract
import os

def extract_text_from_file(file_path: str) -> str:
    """
    Determines if the file is a digital PDF, a scanned PDF, or an image 
    and extracts all available text.
    """
    ext = file_path.split(".")[-1].lower()
    full_text = ""

    if ext == "pdf":
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                # Attempt to extract digital text
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"
                else:
                    # If no text, it's likely a scan. Convert to image and OCR.
                    # This requires 'pdf2image' or similar, but for now, 
                    # we will flag it for the vision layer.
                    pass 
    elif ext in ["jpg", "jpeg", "png", "tiff"]:
        # Direct Image OCR
        full_text = pytesseract.image_to_string(Image.open(file_path))

    return full_text

# Next we will add the Gemini function here to 'identify' the 
# BL Number, Consignee, and Containers from the 'full_text'.