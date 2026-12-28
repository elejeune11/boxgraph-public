"""Model parameters exposed as ports: a constant the paper prints belongs in an input, not in the code."""

from toy_copies import toy_records

from boxgraph.store import load_record
from boxgraph.validate import validate


def _literal_warnings(root):
    return [w for w in validate(load_record(root / "toy"), run=False).warnings if "model.py holds" in w]


def test_a_printed_constant_inside_model_code_draws_a_warning(tmp_path):
    """A model whose code holds a number the record prints as a datum draws a warning naming the datum; the fixture, whose constants are inputs, draws none."""
    root = toy_records(tmp_path)
    assert _literal_warnings(root) == []
    code = root / "toy" / "models" / "decay" / "model.py"
    code.write_text(code.read_text().replace('inputs["kT"]', "4.1"))
    (w,) = _literal_warnings(root)
    assert "decay" in w and "4.1" in w and "kT" in w


def test_small_whole_numbers_and_powers_of_ten_are_not_taken_for_printed_constants(tmp_path):
    """Numbers that code needs for its own sake (0, 1, 2, a power of ten) do not draw the warning even where a datum prints the same number."""
    root = toy_records(tmp_path)
    code = root / "toy" / "models" / "decay" / "model.py"
    code.write_text(code.read_text().replace("(1 / inputs", "(5 / 5 * 1000 / 1e3 / inputs"))  # F = 5 pN is a datum
    assert _literal_warnings(root) == []
