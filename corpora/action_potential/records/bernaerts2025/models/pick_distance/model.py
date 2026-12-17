import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "pick_fails_model", Path(__file__).resolve().parent.parent / "pick_fails" / "model.py")
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    return {"d": _base.pick(inputs["D"]["x"], inputs["D"]["y"], settings["row"])}
