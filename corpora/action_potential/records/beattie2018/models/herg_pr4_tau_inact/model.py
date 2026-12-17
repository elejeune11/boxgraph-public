"""Beattie et al. 2018: the hERG model of Eqs. 3-7 (solver in ../herg_pr3_iv/model.py) under the
inactivation protocol Pr4, and the single-exponential time constant of the current during the
150 ms test step (Appendix B1.7), as plotted for the model in Fig. 5D (middle)."""
import importlib.util
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit

_spec = importlib.util.spec_from_file_location(
    "beattie2018_herg_core", Path(__file__).parent.parent / "herg_pr3_iv" / "model.py")
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)


def fit_single(t, y, guesses):
    best = None
    for tau0 in guesses:
        try:
            popt, _ = curve_fit(lambda tt, a, tau, c: a * np.exp(-tt / tau) + c, t, y,
                                p0=[y[0] - y[-1], tau0, y[-1]], maxfev=20000)
        except RuntimeError:
            continue
        if popt[1] <= 0:
            continue
        sse = float(np.sum((popt[0] * np.exp(-t / popt[1]) + popt[2] - y) ** 2))
        if best is None or sse < best[0]:
            best = (sse, popt)
    if best is None:
        raise RuntimeError("no single-exponential fit converged")
    return float(best[1][1])


def run(inputs, settings):
    p = core.params(inputs)
    v_hold, ek = inputs["V_hold"], inputs["E_K"]
    pre_hold = settings.get("pre_hold_ms", 250.0)
    post_hold = settings.get("post_hold_ms", 200.0)
    dt = settings.get("dt_ms", 0.1)
    fit_start = settings.get("fit_start_ms", 0.0)
    x = core.steady_state(p, v_hold)
    x = core.run_steps(p, x, [(v_hold, pre_hold), (inputs["V_leak"], inputs["t_leak"]), (v_hold, post_hold),
                              (inputs["V_pre"], inputs["t_pre"]), (inputs["V_gap"], inputs["t_gap"])])
    vs = inputs["V_step"]
    tr = core.sample(p, x, vs, inputs["t_test"], dt)
    t = np.arange(len(tr)) * dt
    y = tr[:, 1] * (vs - ek)
    keep = t >= fit_start
    tau = fit_single(t[keep] - t[keep][0], y[keep], [1.0, 3.0, 10.0, 30.0, 100.0])
    return {"tau_inact": tau}
