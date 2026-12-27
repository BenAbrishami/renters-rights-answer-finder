import pytest

from rraf.evaluate import evaluate, load_questions
from rraf.search import Finder, words


@pytest.fixture(scope="module")
def finder() -> Finder:
    return Finder.load()


def test_word_endings_match():
    assert words("increases increasing increased") == words("increase increase increase")


def test_pet_question_finds_the_28_day_rule(finder):
    best = finder.search("My tenant wants a dog. How long do I have to reply?")[0]
    assert "28 days" in best.section["text"]


def test_off_topic_question_is_refused(finder):
    assert finder.search("How do I appeal a parking ticket?") == []


def test_question_with_no_known_words(finder):
    assert finder.search("xyzzy") == []


def test_every_marked_passage_exists(finder):
    ids = {section["id"] for section in finder.sections}
    assert all(row["right"] <= ids for row in load_questions())


def test_no_question_is_in_both_sets():
    rows = load_questions()
    assert len({row["question"].lower() for row in rows}) == len(rows)


def test_every_passage_links_to_gov_uk(finder):
    assert all(s["url"].startswith("https://www.gov.uk/") for s in finder.sections)


def test_scores_match_the_readme(finder):
    result = evaluate(finder, [q for q in load_questions() if q["split"] == "test"])
    assert (result["top_three"], result["answerable"], result["refused"]) == (17, 24, 4)
