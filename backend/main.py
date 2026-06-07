from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import os
from dotenv import load_dotenv

load_dotenv()

from utils.file_handler import save_upload_file, cleanup_file, get_file_type
from tools.ocr_tool import run_ocr
from tools.pdf_tool import extract_pdf_data
from tools.audio_tool import transcribe_audio
from agent.orchestrator import execute_plan

app = FastAPI(title="Agentic AI Application")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/chat")
async def chat_endpoint(
    query: str = Form(...),
    files: Optional[List[UploadFile]] = File(None)
):
    extracted_contents = {}
    saved_files = []

    try:
        if files:
            for file in files:
                file_path = save_upload_file(file)
                saved_files.append(file_path)
                file_type = get_file_type(file.filename, file.content_type)
                
                if file_type == "pdf":
                    res = extract_pdf_data(file_path)
                    extracted_contents[file.filename] = res.get("text", "")
                elif file_type == "image":
                    res = run_ocr(file_path)
                    extracted_contents[file.filename] = res.get("text", "")
                elif file_type == "audio":
                    res = transcribe_audio(file_path)
                    extracted_contents[file.filename] = res.get("transcript", "")
                else:
                    with open(file_path, "r", encoding="utf-8") as f:
                        extracted_contents[file.filename] = f.read()

        # Execute agent plan
        final_response = execute_plan(query, extracted_contents)
        return final_response.model_dump()

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        for fpath in saved_files:
            cleanup_file(fpath)
