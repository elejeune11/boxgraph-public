"""The corpus quantity registry: canonical quantities, the conditions they require, and what is unmapped."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

from boxgraph.store import load_record, load_registry
from boxgraph.synthesis import build_synthesis, to_json
from boxgraph.validate import validate

FX = Path(__file__).parent / "fixtures"


def _corpus(tmp_path: Path, **edits) -> Path:
    """A copy of the registry fixture corpus, with `<path in it>` -> a function that edits the parsed YAML."""
    root = tmp_path / "corpus"
    shutil.copytree(FX / "registry_corpus", root)
    for where, fn in edits.items():
        doc = yaml.safe_load((root / where).read_text())
        fn(doc)
        (root / where).write_text(yaml.safe_dump(doc, sort_keys=False))
    return root


def _entry(doc: list, id_: str) -> dict:
    return next(x for x in doc if x["id"] == id_)


def _report(root: Path, record: str, run: bool = False):
    return validate(load_record(root / "records" / record), run=run)


def test_a_corpus_registry_is_found_beside_the_records_folder():
    """A record finds its corpus's quantities.yaml beside the records folder; a record with none beside it has no registry."""
    reg = load_registry(FX / "registry_corpus" / "records" / "rega")
    assert sorted(reg) == ["bond_lifetime", "pulling_force", "temperature"]
    assert reg["bond_lifetime"].requires == ["temperature"] and reg["bond_lifetime"].group == "kinetics"
    assert load_registry(FX / "toy") is None


def test_a_datum_that_lacks_a_required_condition_draws_a_warning(tmp_path):
    """A datum whose quantity requires temperature in the registry, but names none, draws a warning from validate; one that names it does not."""
    rep = _report(_corpus(tmp_path), "rega")
    w = [x for x in rep.warnings if "requires" in x]
    assert rep.sound and len(w) == 1
    assert "t_bare" in w[0] and "temperature" in w[0] and "bond_lifetime" in w[0]


def test_a_quantity_with_no_canonical_id_draws_a_warning_unless_it_says_it_has_none(tmp_path):
    """A record quantity that neither maps to a canonical quantity nor says it has none is listed in one warning; one that says it has none is not."""
    rep = _report(_corpus(tmp_path), "rega")
    w = [x for x in rep.warnings if "not mapped" in x]
    assert len(w) == 1 and "force" in w[0] and "ratio" not in w[0] and "lifetime" not in w[0]


def test_a_canonical_id_the_registry_does_not_hold_is_an_error(tmp_path):
    """A record quantity mapped to an id the corpus registry does not hold makes the record unsound."""
    root = _corpus(tmp_path, **{"records/rega/quantities.yaml": lambda q: _entry(q, "force").update(canonical="pushing_force")})
    rep = _report(root, "rega")
    assert not rep.sound and any("pushing_force" in e for e in rep.errors)


def test_a_mapped_quantity_must_have_the_dimension_of_its_canonical_quantity(tmp_path):
    """A record quantity mapped to a canonical quantity of another dimension is an error."""
    root = _corpus(tmp_path, **{"records/rega/quantities.yaml": lambda q: _entry(q, "force").update(canonical="bond_lifetime")})
    assert any("dimension" in e and "bond_lifetime" in e for e in _report(root, "rega").errors)


def test_a_quantity_cannot_both_map_and_say_it_has_none(tmp_path):
    """A record quantity that names a canonical id and also says it has none does not load."""
    root = _corpus(tmp_path, **{"records/rega/quantities.yaml": lambda q: _entry(q, "ratio").update(canonical="temperature")})
    from boxgraph.store import RecordLoadError

    try:
        load_record(root / "records" / "rega")
    except RecordLoadError as e:
        assert "canonical" in str(e)
    else:
        raise AssertionError("loaded")


def test_a_corpus_without_a_registry_draws_no_registry_warnings():
    """Records of a corpus that has no quantities.yaml are checked as before: nothing about mapping or required conditions."""
    rep = validate(load_record(FX / "toy"), run=False)
    assert not [w for w in rep.warnings if "not mapped" in w or "requires" in w]


def test_a_required_condition_named_on_one_side_of_a_comparison_is_a_warning(tmp_path):
    """A comparison whose quantity requires a condition that only one side names keeps its verdict and draws a warning; with both sides naming it there is none."""
    both = _report(_corpus(tmp_path / "a"), "regb", run=True)
    assert both.sound and not [w for w in both.warnings if "one side" in w]
    root = _corpus(tmp_path / "b", **{"records/regb/data.yaml": lambda d: _entry(d, "tau_in").pop("conditions")})
    rep = _report(root, "regb", run=True)
    w = [x for x in rep.warnings if "one side" in x]
    assert rep.sound and len(w) == 1 and "cmp_double" in w[0] and "temperature" in w[0]


def test_the_synthesis_lists_every_value_of_a_canonical_quantity_with_its_source(tmp_path):
    """The build lists, for each canonical quantity, every datum mapped to it across records, with its printed value, unit, conditions and page; and what is unmapped."""
    root = _corpus(tmp_path)
    q = to_json(build_synthesis(root / "records", cache_dir=tmp_path / "c"))["quantities"]
    life = next(x for x in q["canonical"] if x["id"] == "bond_lifetime")
    assert life["group"] == "kinetics" and life["requires"] == ["temperature"]
    assert [v["datum"] for v in life["values"]] == ["rega/t_bare", "rega/t_cold", "regb/tau_b", "regb/tau_in"]
    cold = life["values"][1]
    assert cold["printed"] == "4.0" and cold["unit"] == "s" and cold["page"] == 1
    assert cold["conditions"] == {"temperature": "280 K"}  # under the canonical id, whatever the record calls it
    assert q["unmapped"] == [{"record": "rega", "quantity": "force", "data": 1}]
    assert q["missing_conditions"] == [{"datum": "rega/t_bare", "quantity": "bond_lifetime", "requires": ["temperature"]}]


def test_a_synthesis_of_a_corpus_without_a_registry_says_so(tmp_path):
    """Without a registry the synthesis holds no canonical quantities and says there is no registry."""
    root = tmp_path / "records"
    shutil.copytree(FX / "toy", root / "toy")
    q = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))["quantities"]
    assert q == {"registry": False, "mapped": 0, "declared_none": 0, "canonical": [], "unmapped": [],
                 "missing_conditions": [], "mixed_kinds": [], "one_sided": []}


def test_the_quantities_command_reports_coverage(tmp_path):
    """`boxgraph quantities` prints, without building, how many record quantities are mapped, which are not, and which data lack a required condition."""
    root = _corpus(tmp_path)
    r = subprocess.run([sys.executable, "-m", "boxgraph", "quantities", str(root / "records"), "--json"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    assert out["mapped"] == 4 and out["declared_none"] == 1 and out["unmapped"] == [{"record": "rega", "quantity": "force", "data": 1}]
    assert [m["datum"] for m in out["missing_conditions"]] == ["rega/t_bare"]
