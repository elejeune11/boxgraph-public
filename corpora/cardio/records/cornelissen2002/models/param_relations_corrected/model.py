# Variant of param_relations with the log-normal term of Eq. A3 subtracted.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "cornelissen2002_param_relations", Path(__file__).resolve().parent.parent / "param_relations" / "model.py")
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def run(inputs, settings):
    return _m.relations(inputs, -1.0)
