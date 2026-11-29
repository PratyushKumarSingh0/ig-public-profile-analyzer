"""Input and text validation."""

import re
from typing import Dict


class Validator:
    @staticmethod
    def validate_username(username: str) -> bool:
        return bool(username) and bool(re.fullmatch(r"[A-Za-z0-9_.]{1,30}", username.lstrip("@")))

    @staticmethod
    def validate_post(post: Dict) -> bool:
        return (
            "date" in post
            and isinstance(post.get("likes", 0), (int, float))
            and isinstance(post.get("comments", 0), (int, float))
        )

    @staticmethod
    def sanitize_text(text: str) -> str:
        if not text:
            return ""
        text = re.sub(r"<[^>]+>", "", text)
        text = re.sub(r"[\x00-\x1f\x7f-\x9f]", "", text)
        return text[:10000].strip()
