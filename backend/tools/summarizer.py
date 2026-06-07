from openai import OpenAI
import os

def summarize_text(text, query):
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    prompt = f"Context text: {text}\n\nUser Query: {query}\n\nPlease provide a response based on the context and the user query."
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content

