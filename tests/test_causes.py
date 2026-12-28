"""Tallies by root cause: many misses that one question explains are counted as one cause."""

from toy_copies import entry, toy_records

from boxgraph.overview import overview_data
from boxgraph.store import load_record
from boxgraph.synthesis import build_synthesis, to_json
from boxgraph.validate import validate


def _ten(c: list) -> None:
    c.extend({"id": f"cmp_log_{i}", "purpose": "reproduction", "computed": "t_pred", "printed": "logt_printed",
              "explained_by": "q_misprint"} for i in range(10))


def test_ten_misses_one_question_explains_are_one_cause_with_ten_members(tmp_path):
    """Ten comparisons that fail and name the same question appear as one cause with ten members; a miss that names nothing is counted on its own."""
    root = toy_records(tmp_path, **{"toy/comparisons.yaml": _ten})
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    p = syn["papers"]["toy"]
    (cause,) = p["causes"]
    assert cause["cause"] == "q_misprint" and cause["kind"] == "possible_error" and "log t" in cause["text"]
    assert cause["members"] == sorted(f"cmp_log_{i}" for i in range(10))
    assert p["misses"] == {"causes": 1, "explained": 10, "unexplained": 1}  # cmp_log itself names nothing
    assert p["tally"]["not reproduced"] == 11  # the tally by verdict is unchanged
    (top,) = syn["causes"]
    assert top["cause"] == "toy/q_misprint" and len(top["members"]) == 10 and top["members"][0] == "toy/cmp_log_0"
    src = next(s for s in overview_data(syn)["sources"] if s["id"] == "toy")
    assert src["misses"] == p["misses"] and src["causes"][0]["members"] == cause["members"]


def test_an_explanation_counts_only_where_there_is_a_miss(tmp_path):
    """A comparison that names a cause and is reproduced is not a member of it."""
    root = toy_records(tmp_path, **{"toy/comparisons.yaml": lambda c: entry(c, "cmp_good").update(explained_by="q_misprint")})
    p = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))["papers"]["toy"]
    assert p["causes"] == [] and p["misses"] == {"causes": 0, "explained": 0, "unexplained": 1}


def test_explained_by_must_name_a_question_or_a_corrected_model_of_the_record(tmp_path):
    """A comparison whose explained_by names neither a question nor a model with corrections is an error."""
    root = toy_records(tmp_path, **{"toy/comparisons.yaml": lambda c: entry(c, "cmp_log").update(explained_by="q_nowhere")})
    rep = validate(load_record(root / "toy"), run=False)
    assert any("explained_by" in e and "q_nowhere" in e for e in rep.errors)
