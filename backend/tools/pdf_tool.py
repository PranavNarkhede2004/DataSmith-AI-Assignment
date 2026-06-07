import fitz  # PyMuPDF
import re
import os
import uuid
from .ocr_tool import run_ocr

def extract_pdf_data(file_path: str) -> dict:
    doc = fitz.open(file_path)
    full_text = ""
    page_count = len(doc)
    detected_urls = []
    ocr_pages = []

    # Regex for youtube URLs
    yt_regex = re.compile(r'(https?://(?:www\.)?youtube\.com/watch\?v=[\w-]+|https?://youtu\.be/[\w-]+)')

    temp_img_dir = "temp_uploads"

    for page_num in range(page_count):
        page = doc.load_page(page_num)
        text = page.get_text()
        
        if len(text.strip()) < 50:
            # Render to image and OCR
            pix = page.get_pixmap()
            img_path = os.path.join(temp_img_dir, f"page_{uuid.uuid4().hex}.png")
            pix.save(img_path)
            
            ocr_result = run_ocr(img_path)
            ocr_text = ocr_result.get("text", "")
            full_text += ocr_text + "\n"
            ocr_pages.append(page_num + 1)
            
            if os.path.exists(img_path):
                os.remove(img_path)
        else:
            full_text += text + "\n"
            
    # Find URLs
    urls = yt_regex.findall(full_text)
    detected_urls = list(set(urls))

    return {
        "text": full_text.strip(),
        "page_count": page_count,
        "detected_urls": detected_urls,
        "ocr_pages": ocr_pages
    }
