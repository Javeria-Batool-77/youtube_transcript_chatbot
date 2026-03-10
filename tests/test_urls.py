import pytest

from chatbot.urls import get_video_id

VID = "dQw4w9WgXcQ"


@pytest.mark.parametrize(
    "url",
    [
        f"https://www.youtube.com/watch?v={VID}",
        f"https://youtube.com/watch?v={VID}&t=42s",
        f"https://www.youtube.com/watch?feature=share&v={VID}",
        f"https://youtu.be/{VID}",
        f"https://youtu.be/{VID}?si=abc",
        f"https://www.youtube.com/embed/{VID}",
        f"https://www.youtube.com/shorts/{VID}",
        f"https://www.youtube.com/live/{VID}",
        f"  {VID}  ",
    ],
)
def test_get_video_id_valid(url):
    assert get_video_id(url) == VID


@pytest.mark.parametrize("url", ["", None, "not a url", "https://example.com/watch?v=short"])
def test_get_video_id_invalid(url):
    assert get_video_id(url) is None
