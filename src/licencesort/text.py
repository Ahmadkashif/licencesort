"""Cut a licence into words, word pairs and sentences."""
from __future__ import annotations

import hashlib
import re
import unicodedata


def words(text: str) -> list[str]:
    text = unicodedata.normalize("NFKC", text).lower().replace("\u2019", "'")
    text = re.sub(r"https?://\S+|\S+@\S+", " ", text)
    text = re.sub(r"\bnon[- ]?(commercial|profit|exclusive|transferable)", r"non\1", text)
    return re.findall(r"[a-z][a-z']*[a-z]|[a-z]", text)


def terms(ws: list[str]) -> list[str]:
    return ws + [a + " " + b for a, b in zip(ws, ws[1:])]


def sentences(text: str) -> list[str]:
    """Sentences and list points, in order. Lines wrapped in the middle of a sentence are joined."""
    text = re.sub(r"(?m)^[ \t]*(?:[*#/;]|--|//)+[ \t]?", "", text.replace("\r", ""))
    out = []
    for block in re.split(r"\n\s*\n|\n(?=\s*(?:\(?[a-zA-Z0-9]{1,3}[.)]|[-*\u2022])\s)", text):
        block = " ".join(block.split())
        out += [s.strip() for s in re.split(r"(?<=[.;:!?])\s+(?=[\"'(A-Z0-9])", block) if len(words(s)) > 2]
    return out


def shingles(ws: list[str], n: int = 5) -> set[int]:
    """Each run of five words as a number, to find near copies."""
    return {int.from_bytes(hashlib.blake2b(" ".join(ws[i : i + n]).encode(), digest_size=4).digest(), "big") for i in range(max(1, len(ws) - n + 1))}
