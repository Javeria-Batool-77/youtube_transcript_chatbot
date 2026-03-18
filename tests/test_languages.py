from chatbot.languages import DEFAULT_LANGUAGE, LANGUAGES, language_codes


def test_default_is_listed_and_first():
    assert DEFAULT_LANGUAGE in LANGUAGES
    assert list(LANGUAGES)[0] == DEFAULT_LANGUAGE


def test_language_codes_known():
    assert language_codes("Hindi") == ["hi"]
    assert "en" in language_codes("English")


def test_language_codes_unknown_falls_back():
    assert language_codes("Klingon") == LANGUAGES[DEFAULT_LANGUAGE]


def test_every_language_has_codes():
    assert all(codes for codes in LANGUAGES.values())
