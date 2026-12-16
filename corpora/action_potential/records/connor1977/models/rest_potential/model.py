# Resting potential of the five-branch membrane (p. 92): "the membrane voltage will be that value for
# which the different membrane currents ... sum to zero". The most negative zero of the steady-state
# total current with positive slope (see five_branch.rest).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("connor1977_five_branch", Path(__file__).parent.parent / "five_branch" / "model.py")
_fb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fb)


def run(inputs, settings):
    p = {k: inputs[k] for k in _fb.PARAMS if k != "C"}
    p["C"] = 1.0  # not used at steady state
    return {"V_rest": _fb.rest(p)}
