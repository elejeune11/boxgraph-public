# Variant of tone_myo_eq5 with the log-normal term of Eq. A3 subtracted (as coronary_network_corrected).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "cornelissen2002_tone_myo_eq5", Path(__file__).resolve().parent.parent / "tone_myo_eq5" / "model.py")
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def run(inputs, settings):
    return _m.tone(inputs, -1.0)
