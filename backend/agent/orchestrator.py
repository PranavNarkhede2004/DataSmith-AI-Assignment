import time
import re
from typing import Dict, List, Any
from models.schemas import FinalResponse, ToolStep
from agent.intent import detect_intent
from agent.planner import generate_plan
from utils.cost_estimator import estimate_cost

# Import tools
from tools.youtube_tool import fetch_youtube_transcript
from tools.summarizer_tool import summarize
from tools.sentiment_tool import analyze_sentiment
from tools.code_tool import analyze_code
from tools.qa_tool import answer_question

def extract_youtube_url(text: str) -> str:
    yt_regex = re.compile(r'(https?://(?:www\.)?youtube\.com/watch\?v=[\w-]+|https?://youtu\.be/[\w-]+)')
    match = yt_regex.search(text)
    return match.group(0) if match else ""

def execute_plan(query: str, extracted_contents: Dict[str, str]) -> FinalResponse:
    # 1. Combine context
    context_parts = []
    for fname, content in extracted_contents.items():
        context_parts.append(f"--- {fname} ---\n{content}\n")
    
    combined_context = "\n".join(context_parts)
    
    # 2. Intent Detection
    intent = detect_intent(combined_context, query)
    
    if not intent.is_clear:
        return FinalResponse(
            extracted_content=extracted_contents,
            plan_trace=[],
            tool_steps=[],
            final_result="",
            estimated_cost_usd=estimate_cost(combined_context + query),
            clarification_needed=intent.follow_up_question or "Could you clarify what you want me to do?"
        )
        
    # 3. Planning
    plan = generate_plan(intent, query)
    
    # 4. Execution Loop
    current_context = combined_context
    tool_steps = []
    plan_trace = " \u2192 ".join(plan.sequence)
    
    for tool_name in plan.sequence:
        start_time = time.time()
        output = None
        
        try:
            if tool_name == "youtube_tool":
                url = extract_youtube_url(current_context)
                if url:
                    res = fetch_youtube_transcript(url)
                    output = res
                    current_context += f"\nYouTube Transcript:\n{res.get('transcript', '')}"
                else:
                    output = {"error": "No YouTube URL found in context."}
            
            elif tool_name == "summarizer_tool":
                output = summarize(current_context)
                current_context = str(output)
                
            elif tool_name == "sentiment_tool":
                output = analyze_sentiment(current_context)
                current_context = str(output)
                
            elif tool_name == "code_tool":
                output = analyze_code(current_context)
                current_context = str(output)
                
            elif tool_name == "qa_tool":
                output = answer_question(current_context, query)
                current_context = str(output)
                
            else:
                output = {"error": f"Unknown tool: {tool_name}"}
                
        except Exception as e:
            output = {"error": str(e)}
            
        duration = int((time.time() - start_time) * 1000)
        tool_steps.append(ToolStep(tool=tool_name, output=output, duration_ms=duration))
        
    # Estimate Cost (Rough calculation)
    # Tokenizing the combined context + query for a rough input cost
    est_cost = estimate_cost(combined_context + query)
    
    final_result = current_context

    return FinalResponse(
        extracted_content=extracted_contents,
        plan_trace=[plan_trace] if plan_trace else [],
        tool_steps=tool_steps,
        final_result=final_result,
        estimated_cost_usd=est_cost,
        clarification_needed=None
    )
