import os
import json
import google.generativeai as genai

def analyze_code(code_text: str) -> dict:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    schema = {
        "type": "object",
        "properties": {
            "language": {"type": "string"},
            "explanation": {"type": "string"},
            "bugs_detected": {
                "type": "array",
                "items": {"type": "string"}
            },
            "time_complexity": {"type": "string"},
            "space_complexity": {"type": "string"}
        },
        "required": ["language", "explanation", "bugs_detected", "time_complexity", "space_complexity"]
    }

    response = model.generate_content(
        f"You are an expert code reviewer. Analyze this code:\n\n{code_text}",
        generation_config=genai.GenerationConfig(
            response_mime_type="application/json",
            response_schema=schema
        )
    )
    return json.loads(response.text)
