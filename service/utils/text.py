import re
import unicodedata


def sanitize_word(word):
    """Normalize a word or filename fragment for matching.

    Lowercases, normalizes Igbo underdotted vowels, strips whitespace,
    and removes punctuation while keeping letters and digits from
    any script.
    """
    if word is None:
        return ""

    normalized = str(word).lower().translate(str.maketrans({
        "ẹ": "e",
        "ị": "i",
        "ọ": "o",
        "ụ": "u",
    }))
    return re.sub(r"[^\w\s]", "", normalized).strip()


def compare_key(word):
    """Build an accent-insensitive key without changing stored spelling."""
    if word is None:
        return ""

    normalized = unicodedata.normalize("NFD", str(word).lower())
    without_marks = "".join(
        char for char in normalized
        if not unicodedata.combining(char)
    )

    return sanitize_word(without_marks)
