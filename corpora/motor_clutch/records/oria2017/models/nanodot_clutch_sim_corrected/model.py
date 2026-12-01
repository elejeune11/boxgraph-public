# nanodot_clutch_sim with the corrected sign of the ligand-ligand coupling: F = (k_sub I + k_link L) x.
# Everything else is that model's code (simulate with sign = +1). Our code.
import importlib.util
from pathlib import Path

_P = Path(__file__).resolve().parent.parent / "nanodot_clutch_sim" / "model.py"
_spec = importlib.util.spec_from_file_location("oria2017_nanodot_clutch_sim", _P)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    return _base.simulate(dict(inputs), settings, sign=+1.0)
