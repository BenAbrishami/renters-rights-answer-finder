"""Score the finder on questions whose right passages were marked by hand."""

from __future__ import annotations

import csv
from pathlib import Path

from .search import DATA, Finder


def load_questions(path: Path = DATA / "questions.csv") -> list[dict]:
    with open(path, encoding="utf-8") as handle:
        return [
            {**row, "right": set() if row["sections"] == "none" else {int(i) for i in row["sections"].split()}}
            for row in csv.DictReader(handle)
        ]


def evaluate(finder: Finder, questions: list[dict]) -> dict[str, int]:
    result = dict.fromkeys(("answerable", "first", "top_three", "wrongly_refused", "off_topic", "refused"), 0)
    for row in questions:
        ids = [match.section["id"] for match in finder.search(row["question"], top=3)]
        if row["right"]:
            result["answerable"] += 1
            result["first"] += bool(ids) and ids[0] in row["right"]
            result["top_three"] += bool(row["right"] & set(ids))
            result["wrongly_refused"] += not ids
        else:
            result["off_topic"] += 1
            result["refused"] += not ids
    return result


def report() -> str:
    versions = {
        "Plain keywords": Finder.load(heading_weight=0, everyday=False, minimum=0),
        "Final version": Finder.load(),
    }
    lines = []
    for split, label in (("dev", "Practice questions"), ("test", "Held-back questions")):
        rows = [q for q in load_questions() if q["split"] == split]
        for name, finder in versions.items():
            r = evaluate(finder, rows)
            lines.append(
                f"{label:20} {name:15} first {r['first']}/{r['answerable']}  top three {r['top_three']}/{r['answerable']}"
                f"  wrongly refused {r['wrongly_refused']}  off-topic refused {r['refused']}/{r['off_topic']}"
            )
    return "\n".join(lines)
