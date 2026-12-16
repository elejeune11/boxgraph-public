# Variant of vessel_tension with T*max of Eq. 4 at twice its printed size (as coronary_network_fig3a).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "cornelissen2002_vessel_tension", Path(__file__).resolve().parent.parent / "vessel_tension" / "model.py")
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def run(inputs, settings):
    return _m.parts(inputs, 2.0)
