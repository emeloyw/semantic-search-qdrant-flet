def safe_snippet(text: str, max_length: int = 100) -> str:
    text = text.replace("\n", " ").strip()
    return text[:max_length] + "..." if len(text) > max_length else text