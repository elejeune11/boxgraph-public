# The paper's critical-rate criterion (p. 8), rf_c = fi nu(fi)/nu0, with nu/nu0 from Eq. 9
# (model offrate_harmonic) at f = fi (the reader's step, see model.yaml). No prefactor (taken as 1).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "evans1997_offrate_harmonic_c", Path(__file__).resolve().parent.parent / "offrate_harmonic" / "model.py")
_law = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_law)


def run(inputs, settings):
    fi = inputs["fi"]
    nu = _law.run({"f": fi, "Eb": inputs["Eb"]}, {})["nu_ratio"]
    return {"rf_c": fi * nu}
