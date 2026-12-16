# The method-of-lines simulation of simulation_mol (Eqs. 17-18), read at a time t:
# p(t) = -h <eps>(t) (Eq. 11), and lambda(t) = 1/n(t) with n the number of peaks of the profile.
import importlib.util
from pathlib import Path


def _sim():
    path = Path(__file__).resolve().parent.parent / "simulation_mol" / "model.py"
    spec = importlib.util.spec_from_file_location("wang2023_simulation_mol", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(inputs, settings):
    sm = _sim()
    t = float(inputs["t"])
    sol, h = sm.simulate(inputs, settings, t_eval=None)
    y = sol.sol(min(t, sol.t[-1]))
    n = sm.count_peaks(y[:-1], float(settings.get("peak_fraction", 0.0)))
    return {"p": float(-h * y[-1]), "lam": (1.0 / n) if n > 0 else None}
