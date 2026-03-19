"""Fetching a video's transcript from YouTube."""
from youtube_transcript_api import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
)

from .languages import DEFAULT_LANGUAGE, language_codes


class TranscriptError(Exception):
    """Raised with a user-friendly message when a transcript can't be fetched."""


def fetch_snippets(video_id, languages=None):
    """Return the transcript as a list of (text, start_seconds).

    `languages` is a list of caption language codes to try, in order.
    """
    try:
        fetched = YouTubeTranscriptApi().fetch(
            video_id, languages=languages or language_codes(DEFAULT_LANGUAGE)
        )
    except TranscriptsDisabled:
        raise TranscriptError("No captions available for this video.")
    except NoTranscriptFound:
        raise TranscriptError(
            "No transcript found in the selected language. "
            "Try another language from the sidebar."
        )
    except VideoUnavailable:
        raise TranscriptError("This video is unavailable.")
    except Exception as exc:  # network errors, rate limits, etc.
        raise TranscriptError(f"Could not fetch the transcript: {exc}")
    return [(s.text, s.start) for s in fetched]


def snippets_to_text(snippets):
    """Join snippets into one plain-text transcript."""
    return " ".join(text for text, _ in snippets)
