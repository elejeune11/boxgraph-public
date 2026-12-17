import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "best_row_fails_model", Path(__file__).resolve().parent.parent / "best_row_fails" / "model.py")
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    return {"best": _base.best_row(inputs["D"]["x"], inputs["D"]["y"], settings["rows"])}
