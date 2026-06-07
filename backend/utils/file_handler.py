import os
import shutil
from fastapi import UploadFile

UPLOAD_DIR = "temp_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def save_upload_file(upload_file: UploadFile) -> str:
    file_path = os.path.join(UPLOAD_DIR, upload_file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    return file_path

def cleanup_file(file_path: str):
    if os.path.exists(file_path):
        os.remove(file_path)

def get_file_type(filename: str, content_type: str) -> str:
    filename = filename.lower()
    if content_type == "application/pdf" or filename.endswith(".pdf"):
        return "pdf"
    elif (content_type and content_type.startswith("image/")) or filename.endswith((".png", ".jpg", ".jpeg")):
        return "image"
    elif (content_type and content_type.startswith("audio/")) or filename.endswith((".mp3", ".wav", ".m4a")):
        return "audio"
    return "text"
