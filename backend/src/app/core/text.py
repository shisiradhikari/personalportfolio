import math
import unicodedata


def slugify(text: str) -> str:
    """Lowercase, hyphen-separated slug. Keeps non-Latin letters, so Nepali titles work."""
    out = []
    for char in unicodedata.normalize("NFKC", text).lower():
        # L = letters, M = combining marks (Devanagari vowel signs), N = numbers
        out.append(char if unicodedata.category(char)[0] in "LMN" else " ")
    return "-".join("".join(out).split())[:80].strip("-")


def reading_minutes(text: str) -> int:
    return max(1, math.ceil(len(text.split()) / 200))
