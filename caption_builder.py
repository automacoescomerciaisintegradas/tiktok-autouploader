from __future__ import annotations

import re
from collections import Counter
from typing import Any


HASHTAG_PATTERN = re.compile(r"#([a-zA-Z0-9_]{2,40})")


def _walk_json(value: Any):
    if isinstance(value, dict):
        for item in value.values():
            yield from _walk_json(item)
    elif isinstance(value, list):
        for item in value:
            yield from _walk_json(item)
    elif isinstance(value, str):
        yield value


def build_caption_tags(payloads: list[dict[str, Any]], top_n: int = 15) -> list[str]:
    counter: Counter[str] = Counter()
    for payload in payloads:
        for text in _walk_json(payload):
            for tag in HASHTAG_PATTERN.findall(text):
                normalized = f"#{tag.lower()}"
                counter[normalized] += 1
    return [tag for tag, _ in counter.most_common(top_n)]


def save_caption_file(tags: list[str], output_path: str) -> None:
    with open(output_path, "w", encoding="utf-8") as file:
        for tag in tags:
            file.write(f"{tag}\n")

