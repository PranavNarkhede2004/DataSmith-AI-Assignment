import os
import pytesseract
from PIL import Image
import google.generativeai as genai

def run_ocr(file_path: str) -> dict:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    
    try:
        # Primary: Gemini 2.5 Flash Vision
        model = genai.GenerativeModel("gemini-2.5-flash")
        sample_file = genai.upload_file(path=file_path)
        
        response = model.generate_content([
            "Extract all text from this image verbatim.",
            sample_file
        ])
        text = response.text
        
        try:
            genai.delete_file(sample_file.name)
        except:
            pass

        return {
            "text": text,
            "confidence": 0.95,
            "method_used": "gemini-2.5-flash"
        }
    except Exception as e:
        # Fallback: pytesseract
        try:
            img = Image.open(file_path)
            text = pytesseract.image_to_string(img)
            return {
                "text": text.strip(),
                "confidence": 0.70,
                "method_used": "pytesseract"
            }
        except Exception as fallback_e:
            return {
                "text": "",
                "confidence": 0.0,
                "method_used": "failed"
            }
