import os
import google.generativeai as genai

def answer_question(context: str, query: str) -> str:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    prompt = f"You are a Q&A assistant. Answer the user's question using ONLY the provided context. Cite the specific inputs/files you use to form your answer.\n\nContext:\n{context}\n\nQuestion:\n{query}"
    
    response = model.generate_content(prompt)
    return response.text
