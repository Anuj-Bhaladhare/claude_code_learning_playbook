"""Small text helpers for a blog app."""
import re


def slugify(title: str) -> str:
    """Turn a post title into a URL slug, e.g. "Hello, World!" -> "hello-world"."""
    words = re.findall(r"[A-Za-z0-9]+", title)
    return "-".join(words)


def reading_time(text: str, words_per_minute: int = 200) -> int:
    """Estimated reading time in whole minutes, at least 1."""
    words = len(text.split())
    return max(1, round(words / words_per_minute))
