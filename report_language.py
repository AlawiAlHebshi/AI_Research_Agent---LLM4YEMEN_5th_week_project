"""Choose display language from the predominant strong letters in report text."""

import unicodedata


def text_language(text: str, *, fallback: str = "en") -> str:
    """Keep mixed Arabic/acronym text Arabic; neutral text uses the fallback."""
    directions = [unicodedata.bidirectional(char) for char in text]
    rtl = sum(direction in {"R", "AL"} for direction in directions)
    ltr = directions.count("L")
    if rtl == ltr:
        return fallback
    return "ar" if rtl > ltr else "en"
