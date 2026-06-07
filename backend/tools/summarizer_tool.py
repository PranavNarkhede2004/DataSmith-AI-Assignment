import os
import json
import google.generativeai as genai

def summarize(text: str) -> dict:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    schema = {
        "type": "object",
        "properties": {
            "one_line": {"type": "string"},
            "bullets": {
                "type": "array",
                "items": {"type": "string"}
            },
            "five_sentence": {"type": "string"}
        },
        "required": ["one_line", "bullets", "five_sentence"]
    }

    response = model.generate_content(
        f"You are a professional summarizer. Summarize this text:\n\n{text}",
        generation_config=genai.GenerationConfig(
            response_mime_type="application/json",
            response_schema=schema
        )
    )
    return json.loads(response.text)
