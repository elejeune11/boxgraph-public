"""Review state on questions: what a person has looked at leaves the open count and stays in the record."""

import pytest
from toy_copies import FX, entry, toy_records

from boxgraph.overview import overview_data
from boxgraph.store import RecordLoadError, load_record
from boxgraph.synthesis import build_synthesis, to_json

REVIEW = {"status": "dismissed", "reviewed_by": "A. Reviewer", "reviewed_on": "2026-12-21", "note": "the caption is right"}


def test_a_dismissed_question_leaves_the_open_count_and_stays_with_its_reviewer(tmp_path):
    """A question marked dismissed is no longer counted or shown as open, and stays in the record and the synthesis with who reviewed it and when."""
    base = to_json(build_synthesis(toy_records(tmp_path / "a"), cache_dir=tmp_path / "c"))["papers"]["toy"]
    root = toy_records(tmp_path / "b", **{"toy/questions.yaml": lambda q: entry(q, "q_misprint").update(REVIEW)})
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    p = syn["papers"]["toy"]
    assert base["open_questions"] == 1 and p["open_questions"] == 0
    q = next(x for x in p["questions"] if x["id"] == "q_misprint")
    assert q["status"] == "dismissed" and q["reviewed_by"] == "A. Reviewer" and q["reviewed_on"] == "2026-12-21"
    src = next(s for s in overview_data(syn)["sources"] if s["id"] == "toy")
    assert src["questions"] == [] and [r["id"] for r in src["reviewed"]] == ["q_misprint"]


def test_a_question_keeps_being_open_until_someone_reviews_it():
    """A question with no status is open, and counted."""
    q = load_record(FX / "toy").record.questions[0]
    assert q.status == "open" and q.reviewed_by is None


def test_a_review_state_needs_who_and_when(tmp_path):
    """A question marked confirmed, dismissed or fixed upstream without its reviewer and date does not load."""
    root = toy_records(tmp_path, **{"toy/questions.yaml": lambda q: entry(q, "q_misprint").update(status="confirmed")})
    with pytest.raises(RecordLoadError, match="reviewed_by"):
        load_record(root / "toy")


def test_a_bookkeeping_note_is_not_an_open_question(tmp_path):
    """A note of kind bookkeeping stays in the record and is not counted among the open questions."""
    root = toy_records(tmp_path, **{"toy/questions.yaml": lambda q: q.append(
        {"id": "q_note", "kind": "bookkeeping", "about": ["t_good"], "text": "no validation was entered"})})
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    p = syn["papers"]["toy"]
    assert p["open_questions"] == 1 and len(p["questions"]) == 2
    src = next(s for s in overview_data(syn)["sources"] if s["id"] == "toy")
    assert [q["id"] for q in src["questions"]] == ["q_misprint"]


def test_a_records_digest_rests_on_what_is_written_not_on_fields_left_at_their_default(tmp_path):
    """Writing a field at its default value leaves a record's digest unchanged, so a new optional field in the schema does not change the digest of records that do not use it; a changed value does change it."""
    plain = load_record(toy_records(tmp_path / "a") / "toy").digest()
    same = toy_records(tmp_path / "b", **{"toy/questions.yaml": lambda q: entry(q, "q_misprint").update(status="open")})
    other = toy_records(tmp_path / "c", **{"toy/questions.yaml": lambda q: entry(q, "q_misprint").update(text="Another text.")})
    assert load_record(same / "toy").digest() == plain
    assert load_record(other / "toy").digest() != plain
