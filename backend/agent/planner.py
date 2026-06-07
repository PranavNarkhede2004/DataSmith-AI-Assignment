import os
import google.generativeai as genai
from models.schemas import ToolPlan, IntentClassification

def generate_plan(intent: IntentClassification, query: str) -> ToolPlan:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    available_tools = [
        "youtube_tool", "summarizer_tool", "sentiment_tool", 
        "code_tool", "qa_tool"
    ]

    prompt = f"""
You are a planner. Generate a minimal ordered sequence of tool names to execute.
User Intent: {intent.intents}
User Query: {query}
Available Tools: {available_tools}
Note: Base file extraction (ocr, pdf, audio) is already done.
"""

    response = model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(
            response_mime_type="application/json",
            response_schema=ToolPlan
        )
    )
    
    return ToolPlan.model_validate_json(response.text)
