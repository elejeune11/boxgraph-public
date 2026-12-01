# Eq. 6 kinetics (loaded from clutch_kinetics_eq6) with the specific turnover rate constant of
# p. 11 corrected to (Theta_base[AC'][B'] + Theta_actin[CB'][A']) / ([ACB'] + [AC*B']).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "macdonald2008_clutch_kinetics_eq6_for_variant",
    Path(__file__).resolve().parent.parent / "clutch_kinetics_eq6" / "model.py")
_kin = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_kin)


def run(inputs, settings):
    return {"turnover": _kin.solve(inputs, settings, corrected_turnover=True)["turnover"]}
