"""Parsing YouTube links."""
import re

# Handles watch?v=, youtu.be/, /embed/, /shorts/, /live/ and /v/ links.
_ID_PATTERNS = [
    r"(?:youtube\.com|youtube-nocookie\.com)/watch\?(?:.*&)?v=([0-9A-Za-z_-]{11})",
    r"youtu\.be/([0-9A-Za-z_-]{11})",
    r"youtube(?:-nocookie)?\.com/(?:embed|shorts|live|v)/([0-9A-Za-z_-]{11})",
]


def get_video_id(url):
    """Return the 11-character YouTube video ID from a URL, or None."""
    url = (url or "").strip()
    if re.fullmatch(r"[0-9A-Za-z_-]{11}", url):  # a bare video ID was pasted
        return url
    for pattern in _ID_PATTERNS:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None
