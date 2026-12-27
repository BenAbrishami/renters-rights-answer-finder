"""Ask a question: rraf "How much notice must my tenant give?" """

from __future__ import annotations

import argparse
import textwrap

from .evaluate import report
from .search import Finder


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="*")
    parser.add_argument("--score", action="store_true", help="score the finder on the marked questions")
    args = parser.parse_args()
    if args.score:
        print(report())
        return
    if not args.question:
        parser.error("type a question, or use --score")
    matches = Finder.load().search(" ".join(args.question))
    if not matches:
        print("I can't find a clear answer in this guidance. Try other words, or check GOV.UK.")
    for number, match in enumerate(matches, start=1):
        section = match.section
        print(f"\n{number}. {section['heading'] or section['doc']}")
        print(f"   {section['doc']}\n   {section['url']}\n")
        print(textwrap.indent(textwrap.shorten(section["text"], 600, placeholder=" ..."), "   "))


if __name__ == "__main__":
    main()
