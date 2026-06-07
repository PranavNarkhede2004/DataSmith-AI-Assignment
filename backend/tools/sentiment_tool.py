import os
import json
import google.generativeai as genai

def analyze_sentiment(text: str) -> dict:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    schema = {
        "type": "object",
        "properties": {
            "label": {"type": "string", "enum": ["Positive", "Negative", "Neutral", "Mixed"]},
            "confidence": {"type": "number"},
            "justification": {"type": "string"}
        },
        "required": ["label", "confidence", "justification"]
    }

    response = model.generate_content(
        f"You are a sentiment analyzer. Analyze this text:\n\n{text}",
        generation_config=genai.GenerationConfig(
            response_mime_type="application/json",
            response_schema=schema
        )
    )
    return json.loads(response.text)
