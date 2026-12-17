"""Beattie et al. 2018: the hERG model of Eqs. 3-7 (solver in ../herg_pr3_iv/model.py) under the
deactivation protocol Pr5. As Appendix B1.7 says for simulated data, a double exponential is fitted
to the current during the 6 s test step; the faster time constant is the recovery from
inactivation, the slower the deactivation time constant (Fig. 5D, right column)."""
import importlib.util
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

_spec = importlib.util.spec_from_file_location(
    "beattie2018_herg_core_pr5", Path(__file__).parent.parent / "herg_pr3_iv" / "model.py")
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)


def _sse(log_taus, t, y):
    """Least-squares misfit of y = a1 exp(-t/tau1) + a2 exp(-t/tau2) + c, amplitudes solved linearly."""
    tau1, tau2 = np.exp(log_taus)
    a = np.column_stack([np.exp(-t / tau1), np.exp(-t / tau2), np.ones_like(t)])
    coef, *_ = np.linalg.lstsq(a, y, rcond=None)
    r = a @ coef - y
    return float(r @ r)


def fit_double(t, y, n_grid=40):
    """Double-exponential least-squares fit (amplitudes and offset free): a log-spaced grid over
    the two time constants, then a local refinement from the best grid point."""
    grid = np.logspace(np.log10(0.2), np.log10(2 * t[-1]), n_grid)
    best = None
    for i, f in enumerate(grid):
        for s in grid[i + 1:]:
            e = _sse(np.log([f, s]), t, y)
            if best is None or e < best[0]:
                best = (e, np.log([f, s]))
    res = minimize(_sse, best[1], args=(t, y), method="Nelder-Mead",
                   options={"xatol": 1e-8, "fatol": 1e-14 * max(best[0], 1e-30), "maxiter": 4000})
    taus = sorted(np.exp(res.x if res.fun <= best[0] else best[1]).tolist())
    return float(taus[0]), float(taus[1])


def run(inputs, settings):
    p = core.params(inputs)
    v_hold, ek = inputs["V_hold"], inputs["E_K"]
    pre_hold = settings.get("pre_hold_ms", 250.0)
    post_hold = settings.get("post_hold_ms", 200.0)
    dt = settings.get("dt_ms", 0.1)
    x = core.steady_state(p, v_hold)
    x = core.run_steps(p, x, [(v_hold, pre_hold), (inputs["V_leak"], inputs["t_leak"]), (v_hold, post_hold),
                              (inputs["V_pre"], inputs["t_pre"])])
    vs = inputs["V_step"]
    tr = core.sample(p, x, vs, inputs["t_test"], dt)
    t = np.arange(len(tr)) * dt
    y = tr[:, 1] * (vs - ek)
    fast, slow = fit_double(t, y)
    return {"tau_rec": fast, "tau_deact": slow}
