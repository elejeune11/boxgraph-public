# The paper's critical-rate criterion (p. 8), rf_c = fi nu(fi)/nu0, with nu/nu0 from Eq. 7
# (model offrate_ipl_constant) at f = fi (the reader's step, see model.yaml). No prefactor (taken as 1).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "evans1997_offrate_ipl_constant_c", Path(__file__).resolve().parent.parent / "offrate_ipl_constant" / "model.py")
_law = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_law)


def run(inputs, settings):
    fi = inputs["fi"]
    nu = _law.run({"f": fi, "Eb": inputs["Eb"], "n": inputs["n"]}, {})["nu_ratio"]
    return {"rf_c": fi * nu}
