"""Small text-formatting helpers for the UI and prompts."""


def format_timestamp(seconds):
    """Turn seconds into M:SS, or H:MM:SS for videos over an hour."""
    seconds = int(seconds)
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def timestamp_link(video_id, seconds):
    """Link that opens the video at the given second."""
    return f"https://www.youtube.com/watch?v={video_id}&t={int(seconds)}s"


def format_history(history, turns=3):
    """Render the last few (question, answer) pairs for the prompt."""
    recent = history[-turns:]
    if not recent:
        return "None"
    return "\n".join(f"User: {q}\nAssistant: {a}" for q, a in recent)


def chat_to_markdown(history, video_url=""):
    """Export a chat as a Markdown document."""
    lines = ["# YouTube chat", ""]
    if video_url:
        lines += [f"Video: {video_url}", ""]
    for question, answer in history:
        lines += [f"**You:** {question}", "", f"**Bot:** {answer}", ""]
    return "\n".join(lines)
