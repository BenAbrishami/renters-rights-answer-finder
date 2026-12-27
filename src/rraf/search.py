"""Find the official passage that answers a renting question, or say there isn't one."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import snowballstemmer

_stemmer = snowballstemmer.stemmer("english")
DATA = Path(__file__).resolve().parents[2] / "data"

STOP_WORDS = set(
    "a an and any are as at be been by can cannot could did do does for from get give go had has have he her "
    "his how i if in into is it its me much must my no not of on or our she should so some someone than that "
    "the their them then there they this to us was we were what when where which who will with would you your".split()
)

# How people ask, matched to how the guidance is written.
EVERYDAY_WORDS = {
    "dog": "pet", "cat": "pet", "animal": "pet",
    "raise": "increase", "up": "increase", "warning": "notice",
    "kick": "evict", "remove": "evict", "move": "leave",
    "front": "advance", "flatmate": "joint tenant", "share": "joint tenant",
    "missed": "owe", "biggest": "maximum", "walk": "enter",
    "sell": "sale relet", "cost": "fee", "price": "rent", "lost": "replacement",
}


def words(text: str) -> list[str]:
    found = re.findall(r"[a-z0-9]+", text.lower().replace("’", "").replace("'", ""))
    return _stemmer.stemWords([w for w in found if w not in STOP_WORDS])


@dataclass(frozen=True)
class Match:
    section: dict
    score: float


class Finder:
    """BM25 ranking, with extra weight for headings and a list of everyday words."""

    def __init__(self, sections: list[dict], heading_weight: int = 1, everyday: bool = True,
                 k1: float = 1.6, b: float = 0.6, minimum: float = 7.5):
        self.sections, self.everyday, self.minimum = sections, everyday, minimum
        self.k1, self.b = k1, b
        self.counts = [
            Counter(words(s["text"]) + words(s["heading"]) * heading_weight) for s in sections
        ]
        self.lengths = [sum(c.values()) for c in self.counts]
        self.average = sum(self.lengths) / len(self.lengths)
        seen = Counter(w for c in self.counts for w in c)
        n = len(sections)
        self.weight = {w: math.log(1 + (n - k + 0.5) / (k + 0.5)) for w, k in seen.items()}

    @classmethod
    def load(cls, path: Path = DATA / "guidance.json", **options) -> "Finder":
        return cls(json.loads(path.read_text(encoding="utf-8")), **options)

    def query(self, question: str) -> dict[str, float]:
        terms = {w: 1.0 for w in words(question)}
        if self.everyday:
            for raw in re.findall(r"[a-z]+", question.lower()):
                for extra in words(EVERYDAY_WORDS.get(raw, EVERYDAY_WORDS.get(raw.rstrip("s"), ""))):
                    terms.setdefault(extra, 0.7)
        return terms

    def search(self, question: str, top: int = 3) -> list[Match]:
        terms = self.query(question)
        found = []
        for section, count, length in zip(self.sections, self.counts, self.lengths):
            norm = self.k1 * (1 - self.b + self.b * length / self.average)
            score = sum(
                weight * self.weight[t] * count[t] * (self.k1 + 1) / (count[t] + norm)
                for t, weight in terms.items() if t in count
            )
            if score:
                found.append(Match(section, round(score, 2)))
        found.sort(key=lambda m: -m.score)
        return found[:top] if found and found[0].score >= self.minimum else []
