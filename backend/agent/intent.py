import os
import google.generativeai as genai
from models.schemas import IntentClassification

def detect_intent(context: str, query: str) -> IntentClassification:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    prompt = f"""
You are an intent classifier for an autonomous agent. Based on the provided context (extracted from files) and the user's query, determine their unified goal. If the intent is ambiguous and cannot be fulfilled by combining the available tools safely, set is_clear to false and provide a follow_up_question. Otherwise, set is_clear to true and select the relevant intents.

Context:
{context}

User Query:
{query}
"""
    
    response = model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(
            response_mime_type="application/json",
            response_schema=IntentClassification
        )
    )
    
    return IntentClassification.model_validate_json(response.text)
