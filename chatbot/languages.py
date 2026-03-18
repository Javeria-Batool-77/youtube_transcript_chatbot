"""Transcript language options for the sidebar dropdown."""

# Display name -> YouTube caption language codes to try, in order.
LANGUAGES = {
    "Auto (English / Hindi)": ["en", "hi", "en-IN"],
    "English": ["en", "en-US", "en-GB", "en-IN"],
    "Hindi": ["hi"],
    "Urdu": ["ur"],
    "Arabic": ["ar"],
    "Spanish": ["es"],
    "French": ["fr"],
    "German": ["de"],
    "Portuguese": ["pt"],
    "Russian": ["ru"],
    "Turkish": ["tr"],
    "Chinese": ["zh-Hans", "zh-Hant", "zh"],
    "Japanese": ["ja"],
    "Korean": ["ko"],
}

DEFAULT_LANGUAGE = "Auto (English / Hindi)"


def language_codes(name):
    """Caption language codes for a dropdown choice (falls back to the default)."""
    return LANGUAGES.get(name, LANGUAGES[DEFAULT_LANGUAGE])
