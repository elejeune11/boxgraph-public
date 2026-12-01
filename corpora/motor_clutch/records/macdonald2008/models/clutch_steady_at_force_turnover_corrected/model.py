# clutch_steady_at_force with the specific turnover rate constant of p. 11 corrected to
# (Theta_base[AC'][B'] + Theta_actin[CB'][A']) / ([ACB'] + [AC*B']), as in
# clutch_kinetics_eq6_turnover_corrected.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "macdonald2008_clutch_steady_at_force_for_variant",
    Path(__file__).resolve().parent.parent / "clutch_steady_at_force" / "model.py")
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    return {"turnover": _base.solve_at_force(inputs, settings, corrected_turnover=True)["turnover"]}
