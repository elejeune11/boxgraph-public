"""The 1D Monte Carlo motor-clutch simulation (../mc1d_migration) for a substrate
named by its position on a categorical figure axis: 0 the fast-relaxing
substrate (tau_s = tau_fast), 1 the slow-relaxing substrate (tau_s = tau_slow),
as the paper assigns them (SI p. 32).  Everything else is passed through."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "mc1d_migration_model", os.path.join(_here, "..", "mc1d_migration", "model.py"))
_mc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mc)


def run(inputs, settings):
    k = int(round(float(inputs["cond"])))
    if k not in (0, 1):
        raise ValueError(f"category position {inputs['cond']} is neither 0 (fast) nor 1 (slow)")
    p = dict(inputs)
    p["tau_s"] = inputs["tau_fast"] if k == 0 else inputs["tau_slow"]
    return _mc.run(p, settings)
