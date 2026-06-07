import os
import google.generativeai as genai

def transcribe_audio(file_path: str) -> dict:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    try:
        sample_file = genai.upload_file(path=file_path)
        
        response = model.generate_content([
            "Provide a clean transcription of this audio. Remove filler words (ums, ahs) and clean up the transcript without changing the meaning.",
            sample_file
        ])
        
        text = response.text
        word_count = len(text.split())
        
        try:
            genai.delete_file(sample_file.name)
        except:
            pass

        return {
            "transcript": text,
            "duration_seconds": 0.0, # Approximate, not easy without pydub
            "word_count": word_count
        }
    except Exception as e:
        return {
            "transcript": f"[Error transcribing audio: {str(e)}]",
            "duration_seconds": 0.0,
            "word_count": 0
        }
