from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any

class ExtractedContent(BaseModel):
    filename: str
    content: str
    file_type: str

class ToolStep(BaseModel):
    tool: str
    output: Any
    duration_ms: int

class FinalResponse(BaseModel):
    extracted_content: Dict[str, str]
    plan_trace: List[str]
    tool_steps: List[ToolStep]
    final_result: str
    estimated_cost_usd: float
    clarification_needed: Optional[str] = None

class IntentClassification(BaseModel):
    intents: List[str] = Field(description="List of intents: summarize, sentiment, code_explain, qa, youtube_fetch, cross_input_reason, extract_only")
    is_clear: bool = Field(description="Is the user's unified goal clear enough to proceed without asking?")
    follow_up_question: Optional[str] = Field(description="If not clear, the exact question to ask the user")

class ToolPlan(BaseModel):
    sequence: List[str] = Field(description="Ordered list of tool names to execute")
