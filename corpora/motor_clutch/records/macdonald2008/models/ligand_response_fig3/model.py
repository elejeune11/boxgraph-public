# The CHO ligand screen (p. 11): AC/Ctotal at initial B' = B_high minus AC/Ctotal at
# initial B' = B_low, each the state of Eq. 6 at tau_end (loaded from clutch_kinetics_eq6).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "macdonald2008_clutch_kinetics_eq6", Path(__file__).resolve().parent.parent / "clutch_kinetics_eq6" / "model.py")
_kin = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_kin)


def run(inputs, settings):
    base = dict(inputs)
    base["B0"] = inputs["B_low"]
    low = _kin.solve(base, settings)
    base["B0"] = inputs["B_high"]
    high = _kin.solve(base, settings)
    return {"dAC_frac": high["AC_frac"] - low["AC_frac"]}
