from chatbot.formatting import (
    chat_to_markdown,
    format_history,
    format_timestamp,
    timestamp_link,
)

VID = "dQw4w9WgXcQ"


def test_format_timestamp():
    assert format_timestamp(0) == "0:00"
    assert format_timestamp(75) == "1:15"
    assert format_timestamp(3725) == "1:02:05"


def test_timestamp_link():
    assert timestamp_link(VID, 90.7) == f"https://www.youtube.com/watch?v={VID}&t=90s"


def test_format_history_limits_turns():
    history = [("q1", "a1"), ("q2", "a2"), ("q3", "a3"), ("q4", "a4")]
    text = format_history(history, turns=2)
    assert "q3" in text and "q4" in text and "q1" not in text
    assert format_history([]) == "None"


def test_chat_to_markdown():
    md = chat_to_markdown([("hi", "hello")], "https://youtu.be/x")
    assert "**You:** hi" in md and "**Bot:** hello" in md and "Video: https://youtu.be/x" in md

