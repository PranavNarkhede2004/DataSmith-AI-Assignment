import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
import io
from main import app
from models.schemas import IntentClassification, ToolPlan, FinalResponse, ToolStep

client = TestClient(app)

# Helper to create dummy files
def get_dummy_file(filename: str, content: bytes, content_type: str):
    return (filename, io.BytesIO(content), content_type)

@patch("agent.orchestrator.detect_intent")
@patch("agent.orchestrator.generate_plan")
@patch("tools.audio_tool.transcribe_audio")
@patch("tools.summarizer_tool.summarize")
def test_audio_transcription_summary(mock_summarize, mock_transcribe, mock_plan, mock_intent):
    # Test 1 - Audio Transcription + Summary
    mock_transcribe.return_value = {"transcript": "This is a test audio.", "duration_seconds": 60, "word_count": 5}
    mock_intent.return_value = IntentClassification(intents=["summarize"], is_clear=True, follow_up_question=None)
    mock_plan.return_value = ToolPlan(sequence=["summarizer_tool"])
    mock_summarize.return_value = {"one_line": "summary", "bullets": ["1", "2", "3"], "five_sentence": "long summary"}
    
    response = client.post(
        "/chat",
        data={"query": "Summarize this audio"},
        files=[("files", get_dummy_file("test.mp3", b"dummy_audio", "audio/mpeg"))]
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "one_line" in str(data["final_result"])
    assert "bullets" in str(data["final_result"])

@patch("agent.orchestrator.detect_intent")
@patch("agent.orchestrator.generate_plan")
@patch("tools.pdf_tool.extract_pdf_data")
@patch("tools.qa_tool.answer_question")
def test_pdf_nl_query(mock_qa, mock_pdf, mock_plan, mock_intent):
    # Test 2 - PDF + NL Query
    mock_pdf.return_value = {"text": "Meeting notes: action item 1, action item 2"}
    mock_intent.return_value = IntentClassification(intents=["qa"], is_clear=True)
    mock_plan.return_value = ToolPlan(sequence=["qa_tool"])
    mock_qa.return_value = "The action items are 1 and 2."
    
    response = client.post(
        "/chat",
        data={"query": "What are the action items?"},
        files=[("files", get_dummy_file("notes.pdf", b"dummy_pdf", "application/pdf"))]
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "action items" in data["final_result"].lower()
    assert "qa_tool" in data["plan_trace"][0]

@patch("agent.orchestrator.detect_intent")
@patch("agent.orchestrator.generate_plan")
@patch("tools.ocr_tool.run_ocr")
@patch("tools.code_tool.analyze_code")
def test_image_code_explain(mock_code, mock_ocr, mock_plan, mock_intent):
    # Test 3 - Image with Code
    mock_ocr.return_value = {"text": "def foo(): pass", "method_used": "gpt-4o-vision"}
    mock_intent.return_value = IntentClassification(intents=["code_explain"], is_clear=True)
    mock_plan.return_value = ToolPlan(sequence=["code_tool"])
    mock_code.return_value = {"language": "python", "explanation": "It's a function.", "bugs_detected": [], "time_complexity": "O(1)", "space_complexity": "O(1)"}
    
    response = client.post(
        "/chat",
        data={"query": "Explain"},
        files=[("files", get_dummy_file("code.png", b"dummy_img", "image/png"))]
    )
    
    data = response.json()
    assert "code_tool" in data["plan_trace"][0]
    assert "explanation" in str(data["final_result"])

@patch("agent.orchestrator.detect_intent")
@patch("agent.orchestrator.generate_plan")
@patch("tools.pdf_tool.extract_pdf_data")
@patch("tools.youtube_tool.fetch_youtube_transcript")
@patch("tools.summarizer_tool.summarize")
def test_cross_input_chain(mock_sum, mock_yt, mock_pdf, mock_plan, mock_intent):
    # Test 4 - Cross-Input Multi-Tool Chain
    mock_pdf.return_value = {"text": "Watch this: https://youtube.com/watch?v=123", "detected_urls": ["https://youtube.com/watch?v=123"]}
    mock_intent.return_value = IntentClassification(intents=["youtube_fetch", "summarize"], is_clear=True)
    mock_plan.return_value = ToolPlan(sequence=["youtube_tool", "summarizer_tool"])
    mock_yt.return_value = {"transcript": "video words"}
    mock_sum.return_value = {"one_line": "video summary", "bullets": ["1", "2", "3"], "five_sentence": "..."}
    
    response = client.post(
        "/chat",
        data={"query": "Summarize the YouTube video in this PDF"},
        files=[("files", get_dummy_file("doc.pdf", b"dummy", "application/pdf"))]
    )
    
    data = response.json()
    assert "youtube_tool \u2192 summarizer_tool" in data["plan_trace"][0]
    assert "one_line" in str(data["final_result"])

@patch("agent.orchestrator.detect_intent")
@patch("agent.orchestrator.generate_plan")
@patch("tools.audio_tool.transcribe_audio")
@patch("tools.pdf_tool.extract_pdf_data")
@patch("tools.qa_tool.answer_question")
def test_multi_file_compare(mock_qa, mock_pdf, mock_audio, mock_plan, mock_intent):
    # Test 5 - Multi-File Comparison
    mock_audio.return_value = {"transcript": "Audio about apples"}
    mock_pdf.return_value = {"text": "PDF about oranges"}
    mock_intent.return_value = IntentClassification(intents=["qa", "cross_input_reason"], is_clear=True)
    mock_plan.return_value = ToolPlan(sequence=["qa_tool"])
    mock_qa.return_value = "They discuss different topics: apples vs oranges."
    
    response = client.post(
        "/chat",
        data={"query": "Do these discuss the same topic?"},
        files=[
            ("files", get_dummy_file("1.mp3", b"dummy", "audio/mpeg")),
            ("files", get_dummy_file("2.pdf", b"dummy", "application/pdf"))
        ]
    )
    
    data = response.json()
    assert "qa_tool" in data["plan_trace"][0]
    assert "apples vs oranges" in str(data["final_result"])
