from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter
import re

def fetch_youtube_transcript(url: str) -> dict:
    video_id_match = re.search(r'(?:v=|/)([0-9A-Za-z_-]{11}).*', url)
    if not video_id_match:
        return {"error": "Invalid YouTube URL"}
    
    video_id = video_id_match.group(1)
    
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        formatter = TextFormatter()
        transcript = formatter.format_transcript(transcript_list)
        return {
            "transcript": transcript,
            "video_id": video_id,
            "language": "en" # simplification for this implementation
        }
    except Exception as e:
        return {"error": "Transcript not available for this video"}
