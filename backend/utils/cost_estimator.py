def estimate_tokens(text: str) -> int:
    return len(text) // 4  # rough heuristic

def estimate_cost(input_text: str = "", is_vision: bool = False, is_audio: bool = False, audio_seconds: float = 0) -> float:
    # Gemini 2.5 Flash pricing (approx)
    # $0.075 per 1M input tokens, $0.30 per 1M output tokens
    # It is mostly free for under 15 RPM
    cost = 0.0
    if input_text:
        tokens = estimate_tokens(input_text)
        cost += (tokens / 1_000_000.0) * 0.075
    if is_vision:
        # approx 258 tokens per image
        cost += (258 / 1_000_000.0) * 0.075
    if is_audio:
        # approx 1000 tokens per minute
        cost += ((audio_seconds / 60.0) * 1000 / 1_000_000.0) * 0.075
    return cost
