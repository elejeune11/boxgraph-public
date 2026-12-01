# The paper's criterion for the critical rate (p. 8): the time to reach fi under the ramp equals the
# spontaneous lifetime, fi/(df/dt) ~ 1/nu(f -> 0). Scaled: rf = (df/dt)/(nu0 fa), so rf_c = fi nu/nu0,
# with nu/nu0 from Eq. 8 (model offrate_ipl_hydro) at f = fi (the reader's step, see model.yaml).
# Printed with "~": no prefactor (taken as 1).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "evans1997_offrate_ipl_hydro_c", Path(__file__).resolve().parent.parent / "offrate_ipl_hydro" / "model.py")
_law = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_law)


def run(inputs, settings):
    fi = inputs["fi"]
    nu = _law.run({"f": fi, "Eb": inputs["Eb"], "n": inputs["n"]}, {})["nu_ratio"]
    return {"rf_c": fi * nu}
