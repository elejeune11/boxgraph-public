"""Sign and reference conventions: a value printed relative to a reference is converted when records are compared."""

from toy_copies import entry, toy_records

from boxgraph.store import load_record
from boxgraph.synthesis import build_synthesis, to_json
from boxgraph.validate import validate

VAL = "toy2/val_lifetime_vs_toy_curve"


def _flipped(convention: dict, added: dict | None = None, declared_here: bool = True):
    """toy's curve with its forces printed as -(F - F0), F0 = 10 pN: the same curve in another convention."""
    def data(d):
        entry(d, "t_curve")["table"]["index"] = ["10", "5", "0"]
        if added is None and convention.get("relative_to"):
            d.append({"id": "F0", "quantity": "force_ref", "unit": "pN", "origin": "reported", "printed": "10",
                      "citation": {"page": 1, "quote": "F = 5 pN"}})

    def quantities(q):
        entry(q, "force")["convention"] = convention
        q.append({"id": "force_ref", "name": "reference force", "dimension": "[mass] * [length] / [time] ** 2"})

    def here(q):  # the record that takes the curve says how its own force is printed: as the value itself
        entry(q, "f")["convention"] = {"sign": 1, "reference": "absolute"}

    edits = {"toy/data.yaml": data, "toy/quantities.yaml": quantities}
    if declared_here:
        edits["toy2/quantities.yaml"] = here
    if added is not None:
        edits["toy/added.yaml"] = lambda a: a.append(added)
    return edits


def _val(root, tmp_path):
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    return next(v for v in syn["validations"] if v["id"] == VAL)


def test_a_value_in_a_relative_convention_is_converted_when_its_reference_is_given(tmp_path):
    """A curve whose index is printed with the opposite sign, relative to a reference the record gives, is converted before another record's model is run on it, and the validation says so; the printed values stay as printed."""
    plain = _val(toy_records(tmp_path / "a"), tmp_path / "a")
    root = toy_records(tmp_path / "b", **_flipped({"reference": "relative", "sign": -1, "relative_to": "F0"}))
    v = _val(root, tmp_path / "b")
    assert v["status"] == "checked" and v["verdict"] == plain["verdict"] == "reproduced"
    assert sorted(v["computed_value"]) == sorted(plain["computed_value"])
    assert any("convention" in c and "toy/F0" in c for c in v["correspondences"])
    assert next(d for d in load_record(root / "toy").record.data if d.id == "t_curve").table.index == ["10", "5", "0"]


def test_without_the_conversion_the_same_curve_would_not_be_reproduced(tmp_path):
    """The same reordered curve with no convention declared is taken as printed, and the model misses it: the conversion is what makes the comparison right."""
    root = toy_records(tmp_path, **{"toy/data.yaml": lambda d: entry(d, "t_curve")["table"].update(index=["10", "5", "0"])})
    assert _val(root, tmp_path)["verdict"] == "not reproduced"


def test_a_convention_declared_on_one_side_only_converts_nothing(tmp_path):
    """Where the record that takes a value declares no convention for it, the value is taken as printed and the validation says a convention is declared on one side only: an undeclared quantity is not assumed to be absolute."""
    root = toy_records(tmp_path, **_flipped({"reference": "relative", "sign": -1, "relative_to": "F0"}, declared_here=False))
    v = _val(root, tmp_path)
    assert v["verdict"] == "not reproduced"  # as printed, the reordered curve is missed, exactly as with no convention at all
    assert any("declares no convention" in c and "toy2/f" in c for c in v["correspondences"])


def test_two_records_in_the_same_relative_convention_need_no_conversion(tmp_path):
    """A curve taken by a record that prints the quantity in the same convention, relative to its own equal reference, arrives unchanged."""
    def here(q):
        entry(q, "f")["convention"] = {"sign": -1, "reference": "relative", "relative_to": "f_ref"}

    def ref(a):
        a.append({"id": "f_ref", "quantity": "f", "unit": "pN", "printed": "10", "basis": "test fixture: toy2's own reference force"})

    edits = _flipped({"reference": "relative", "sign": -1, "relative_to": "F0"})
    edits.update({"toy2/quantities.yaml": here, "toy2/added.yaml": ref})
    v = _val(toy_records(tmp_path, **edits), tmp_path)
    assert v["status"] == "checked" and v["verdict"] == "not reproduced"  # toy2's model then sees -(F - 10), as toy prints it
    assert any("convention" in c and "toy2/f_ref" in c for c in v["correspondences"])


def test_a_relative_value_with_no_reference_blocks_the_comparison(tmp_path):
    """A quantity declared relative to a reference the record neither gives nor adds cannot be compared across records: the validation is not checked and says why."""
    root = toy_records(tmp_path, **_flipped({"reference": "relative", "sign": -1}))
    v = _val(root, tmp_path)
    assert v["status"].startswith("cannot be checked") and "reference" in v["status"] and v.get("verdict") is None
    assert any("force" in w and "reference" in w for w in validate(load_record(root / "toy"), run=False).warnings)


def test_an_added_reference_runs_the_comparison_and_reports_what_its_alternatives_allow(tmp_path):
    """Where the reference is an added input with alternatives, the comparison runs at the chosen value and reports the verdict under each alternative."""
    added = {"id": "F0", "quantity": "force_ref", "unit": "pN", "printed": "10", "alternatives": ["12"],
             "basis": "test fixture: the reference force is not printed"}
    root = toy_records(tmp_path, **_flipped({"reference": "relative", "sign": -1, "relative_to": "F0"}, added))
    v = _val(root, tmp_path)
    assert v["status"] == "checked" and v["verdict"] == "reproduced"
    (alt,) = v["alternatives"]
    assert alt["overrides"] == {"toy/F0": "12"} and alt["verdict"] == "not reproduced" and v["depends_on_added"] is True


def test_a_convention_must_name_a_value_of_the_record(tmp_path):
    """A convention relative to an id the record does not hold is an error."""
    root = toy_records(tmp_path, **{"toy/quantities.yaml": lambda q: entry(q, "force").update(
        convention={"reference": "relative", "relative_to": "nowhere"})})
    assert any("convention" in e and "nowhere" in e for e in validate(load_record(root / "toy"), run=False).errors)


def _both_relative(tmp_path, registry: bool):
    """toy prints its forces as -(F - 10 pN); toy2 takes them as -(f - 3 pN): each relative to its own reference."""
    def here(q):
        entry(q, "f")["convention"] = {"sign": -1, "reference": "relative", "relative_to": "f_ref"}
        q.append({"id": "f_reference", "name": "reference force", "dimension": "[force]", **({"canonical": "reference_force"} if registry else {})})

    def ref(a):
        a.append({"id": "f_ref", "quantity": "f_reference", "unit": "pN", "printed": "3", "basis": "test fixture: toy2's own reference force"})

    def there(q):
        if registry:
            entry(q, "force_ref")["canonical"] = "reference_force"

    edits = _flipped({"reference": "relative", "sign": -1, "relative_to": "F0"})
    quantities = edits["toy/quantities.yaml"]
    edits.update({"toy2/quantities.yaml": here, "toy2/added.yaml": ref,
                  "toy/quantities.yaml": lambda q: (quantities(q), there(q))})
    root = toy_records(tmp_path, **edits)
    if registry:
        (root.parent / "quantities.yaml").write_text(
            '- {id: reference_force, name: the force displacements are counted from, group: mechanics, dimension: "[force]"}\n')
    return _val(root, tmp_path)


def test_displacements_from_the_same_kind_of_reference_are_carried_over_not_shifted(tmp_path):
    """Two quantities each printed relative to its own record's reference of the same canonical quantity are the same displacement: the value crosses with its sign only, however the two references differ; with references of no common canonical quantity it goes through absolute terms and is shifted by their difference."""
    carried = _both_relative(tmp_path / "a", registry=True)
    shifted = _both_relative(tmp_path / "b", registry=False)
    printed = _val(toy_records(tmp_path / "c", **{"toy/data.yaml": lambda d: entry(d, "t_curve")["table"].update(index=["10", "5", "0"])}), tmp_path / "c")
    assert sorted(carried["computed_value"]) == sorted(printed["computed_value"]) != sorted(shifted["computed_value"])
    assert any("carried over" in c and "reference_force" in c for c in carried["correspondences"])
    assert not carried["depends_on_added"]  # the references are not used, so their alternatives are not tried


def test_a_difference_crosses_with_its_sign_and_cannot_be_made_absolute(tmp_path):
    """A quantity that is a difference of two values (`reference: difference`) is taken from a relative one with only its sign converted, and cannot be compared with an absolute one: the validation is not checked and says why."""
    def diff(q):
        entry(q, "f")["convention"] = {"sign": 1, "reference": "difference"}

    edits = _flipped({"reference": "relative", "sign": -1, "relative_to": "F0"})
    edits["toy2/quantities.yaml"] = diff
    v = _val(toy_records(tmp_path / "a", **edits), tmp_path / "a")
    assert v["status"] == "checked" and any("difference" in c and "sign" in c for c in v["correspondences"])
    edits = _flipped({"reference": "absolute", "sign": -1})
    edits["toy2/quantities.yaml"] = diff
    v = _val(toy_records(tmp_path / "b", **edits), tmp_path / "b")
    assert v["status"].startswith("cannot be checked") and "difference" in v["status"]
