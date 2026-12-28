"""Products read from the records and the build: parameter lineage, unlinked sources, the review queue, queries."""

import json
import subprocess
import sys

from toy_copies import entry, registry_corpus, toy_records

from boxgraph.store import load_record
from boxgraph.synthesis import build_synthesis, to_json
from boxgraph.validate import validate


def _syn(root, tmp_path):
    return to_json(build_synthesis(root, cache_dir=tmp_path / "c"))


# ---- parameter lineage ------------------------------------------------------------


def test_a_value_printed_identically_in_two_records_with_no_cited_link_is_a_candidate(tmp_path):
    """Two records that print the same value of one canonical quantity, with no cited link between them, give a candidate link in that quantity's lineage table."""
    root = registry_corpus(tmp_path, **{"records/rega/data.yaml": lambda d: entry(d, "t_bare").update(printed="1.0")})
    table = next(t for t in _syn(root / "records", tmp_path)["parameter_lineage"] if t["quantity"] == "bond_lifetime")
    assert table["candidates"] == [{"a": "rega/t_bare", "b": "regb/tau_in", "printed": "1.0", "unit": "s"}]
    assert table["joined"] == [{"a": "rega/t_bare", "b": "regb/tau_in", "how": "identical"}]
    row = next(v for v in table["values"] if v["datum"] == "rega/t_bare")
    assert row["page"] == 1 and row["specimen"] == "bond 9" and row["record"] == "rega"


def test_a_cited_value_is_joined_to_its_source_and_is_not_a_candidate(tmp_path):
    """A value a record says it takes from another record's datum is joined to it as cited, and is not offered as a candidate; values that differ are not joined."""
    root = registry_corpus(tmp_path, **{
        "records/rega/data.yaml": lambda d: entry(d, "t_bare").update(printed="1.0"),
        "records/regb/data.yaml": lambda d: entry(d, "tau_in").update(from_source="rega", from_datum="t_bare")})
    table = next(t for t in _syn(root / "records", tmp_path)["parameter_lineage"] if t["quantity"] == "bond_lifetime")
    assert table["joined"] == [{"a": "rega/t_bare", "b": "regb/tau_in", "how": "cited"}] and table["candidates"] == []
    plain = next(t for t in _syn(registry_corpus(tmp_path / "p") / "records", tmp_path / "p")["parameter_lineage"]
                 if t["quantity"] == "bond_lifetime")
    assert plain["joined"] == [] and plain["candidates"] == []


def test_a_printed_range_is_not_identical_to_the_value_at_its_middle(tmp_path):
    """A value printed as a range is not joined to another record's value that happens to sit at its midpoint."""
    root = registry_corpus(tmp_path, **{"records/rega/data.yaml": lambda d: entry(d, "t_bare").update(printed="0 to 2")})
    table = next(t for t in _syn(root / "records", tmp_path)["parameter_lineage"] if t["quantity"] == "bond_lifetime")
    assert table["joined"] == [] and table["candidates"] == []


# ---- unlinked sources -------------------------------------------------------------


def test_a_source_with_no_tested_link_is_listed_with_the_reason_its_record_gives(tmp_path):
    """A record with no tested link to another, whose declined.yaml says why nothing was entered, is listed as unlinked with that reason and grouped by its cause; one that says nothing is listed as not said."""
    root = registry_corpus(tmp_path, **{"records/rega/declined.yaml": lambda d: d.append(
        {"id": "no_rel_regb", "job": "relate", "with": "regb", "cause": "no_shared_port",
         "reason": "regb's model takes a lifetime and gives a lifetime; rega has no model"})})
    un = _syn(root / "records", tmp_path)["unlinked"]
    a = next(s for s in un["sources"] if s["record"] == "rega")
    assert a["declined"][0]["reason"].startswith("regb's model") and a["causes"] == ["no_shared_port"]
    assert next(s for s in un["sources"] if s["record"] == "regb")["causes"] == ["not said"]
    assert un["by_cause"] == {"no_shared_port": ["rega"], "not said": ["regb"]}


def test_sources_joined_by_a_tested_link_are_not_listed_as_unlinked(tmp_path):
    """Two records joined by a tested relation or a checked validation are not among the unlinked sources."""
    assert _syn(toy_records(tmp_path), tmp_path)["unlinked"]["sources"] == []


def test_a_declined_entry_must_name_another_record(tmp_path):
    """A declined entry that names its own record as the other side is an error."""
    root = registry_corpus(tmp_path, **{"records/rega/declined.yaml": lambda d: d.append(
        {"id": "self", "with": "rega", "cause": "no_citation", "reason": "x"})})
    assert any("declined" in e and "rega" in e for e in validate(load_record(root / "records" / "rega"), run=False).errors)


# ---- review queue -----------------------------------------------------------------


def _queue(tmp_path, **question):
    def questions(q):
        q.append({"id": "q_k0", "kind": "possible_error", "about": ["k0"], "text": "k0 may be misprinted.", **question})
        q.append({"id": "q_len", "kind": "possible_error", "about": ["x_wrong"], "text": "A length no run uses."})

    def comparisons(c):
        for i in range(10):
            c.append({"id": f"cmp_more{i}", "purpose": "reproduction", "computed": "t_pred", "printed": "t_good"})

    root = toy_records(tmp_path, **{"toy/questions.yaml": questions, "toy/comparisons.yaml": comparisons})
    return _syn(root, tmp_path)["review_queue"]


def test_a_possible_error_many_verdicts_rest_on_ranks_above_one_nothing_rests_on(tmp_path):
    """In the review queue a possible error that ten comparisons depend on ranks above one that nothing depends on, and says where to look."""
    q = _queue(tmp_path)
    ids = [e["id"] for e in q]
    assert ids.index("toy/q_k0") < ids.index("toy/q_len")
    top = next(e for e in q if e["id"] == "toy/q_k0")
    assert top["verdicts"] >= 10 and top["records"] >= 1 and top["kind"] == "possible_error"
    assert top["page"] == 1 and top["quote"] == "k0 = 0.2 /s" and "toy/run_decay" in top["runs"]
    assert next(e for e in q if e["id"] == "toy/q_len")["verdicts"] == 0
    assert [e["rank"] for e in q] == list(range(1, len(q) + 1))


def test_a_reviewed_question_leaves_the_review_queue(tmp_path):
    """A question a person has reviewed is no longer in the review queue."""
    q = _queue(tmp_path, status="dismissed", reviewed_by="a reader", reviewed_on="2026-12-21")
    assert "toy/q_k0" not in [e["id"] for e in q] and "toy/q_len" in [e["id"] for e in q]


def test_a_refuted_relation_is_in_the_review_queue_and_a_miss_is_listed_once(tmp_path):
    """The review queue holds a stated relation the test refutes beside the open possible errors; a miss an open question is about is listed once, under the question."""
    q = _syn(toy_records(tmp_path), tmp_path)["review_queue"]
    assert {"possible_error", "refuted_relation"} <= {e["kind"] for e in q}
    assert "toy/cmp_log" not in [e["id"] for e in q]
    assert "toy/cmp_log" in next(e for e in q if e["id"] == "toy/q_misprint")["rests_on_it"]


def test_a_miss_nothing_explains_is_in_the_review_queue(tmp_path):
    """A not-reproduced comparison that no question is about and nothing explains is in the review queue as an unexplained miss."""
    root = toy_records(tmp_path, **{"toy/questions.yaml": lambda q: q.clear()})
    q = _syn(root, tmp_path)["review_queue"]
    assert next(e for e in q if e["id"] == "toy/cmp_log")["kind"] == "unexplained_miss"


# ---- query ------------------------------------------------------------------------


def _query(syn_file, *args):
    r = subprocess.run([sys.executable, "-m", "boxgraph", "query", str(syn_file), *args], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


def test_one_command_lists_every_printed_value_of_a_canonical_quantity(tmp_path):
    """`boxgraph query SYNTHESIS values --quantity ID` lists every printed value of that canonical quantity with its source and page."""
    f = tmp_path / "synthesis.json"
    f.write_text(json.dumps(_syn(registry_corpus(tmp_path) / "records", tmp_path), default=str))
    out = _query(f, "values", "--quantity", "bond_lifetime")
    for datum, printed in (("rega/t_cold", "4.0"), ("rega/t_bare", "2.5"), ("regb/tau_in", "1.0"), ("regb/tau_b", "2.0")):
        line = next(ln for ln in out.splitlines() if datum in ln)
        assert printed in line and "p. 1" in line
    rows = json.loads(_query(f, "values", "--quantity", "bond_lifetime", "--json"))
    assert [r["datum"] for r in rows] == ["rega/t_bare", "rega/t_cold", "regb/tau_b", "regb/tau_in"]


def test_verdicts_and_findings_can_be_queried_by_purpose_miss_and_kind(tmp_path):
    """`boxgraph query` lists verdicts by purpose, verdict word and least size of miss, and findings by kind."""
    f = tmp_path / "synthesis.json"
    f.write_text(json.dumps(_syn(toy_records(tmp_path), tmp_path), default=str))
    rows = json.loads(_query(f, "verdicts", "--purpose", "reproduction", "--verdict", "not reproduced", "--json"))
    assert "toy/cmp_log" in [r["id"] for r in rows] and all(r["verdict"] == "not reproduced" for r in rows)
    big = json.loads(_query(f, "verdicts", "--min-miss", "0.5", "--json"))
    assert big and all(r["relative_miss"] >= 0.5 for r in big)
    found = json.loads(_query(f, "findings", "--kind", "not_reproduced", "--json"))
    assert found and all(x["kind"] == "not_reproduced" for x in found)
    assert "toy" in _query(f, "search", "lifetime")


def test_the_overview_page_has_a_search_box_over_sources_models_and_questions(tmp_path):
    """The overview page carries a search box and an index of every source, model and question to search."""
    from boxgraph.overview import render_overview

    html = render_overview(build_synthesis(toy_records(tmp_path), cache_dir=tmp_path / "c"), tmp_path / "o", title="t").read_text()
    assert 'id="ov-search"' in html and "ov-search-index" in html
    assert "toy/decay" in html and "q_misprint" in html
