# Velocity theta and pulse height of the stable and unstable asymptotic waveforms of Eq. (25) at a
# given mu (Fig. 15).
#   beta xi''' - xi'' - mu (1 - xi + eps xi^2) xi' - xi = 0,  beta = theta^-2           (25), (26)
#   started as in Eq. (29): xi = Delta, xi' = lambda0 Delta, xi'' = lambda0^2 Delta.
# Shooting as in Figs. 12-14: after its first peak a trajectory either falls away downward (as
# curves 2 and 4 of Figs. 13, 14) or turns back up (curves 1, 3 and 5). A single-pulse waveform
# (xi -> 0 after one hump) is a beta where this first-excursion fate changes. Trajectories fall away
# for beta between the stable waveform's beta (lower end, faster wave) and the unstable one's
# (upper end). The fate is judged on the first excursion only, because at large mu (beyond the
# paper's mu = 3 case) a trajectory past the unstable end can make a second hump and still escape
# downward later. The ends are located on a logarithmic beta grid and refined by bisection; the
# pulse height is the first peak of xi at the refined end.
import importlib.util
import os

import numpy as np
from scipy.integrate import solve_ivp

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "nagumo1962_asymptotic_wave_eq25", os.path.join(_here, "..", "asymptotic_wave_eq25", "model.py"))
_wave = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_wave)


def _first_excursion(beta, mu, eps, s):
    """(fate, height): fate -1 if xi escapes downward before any local minimum after its first peak,
    +1 if it turns back up (a local minimum) or escapes upward, 0 if undecided by tau_max."""
    lam = _wave._lambda0(beta, mu)
    d = s["delta"]

    def rhs(t, y):
        x, xp, xpp = y
        return [xp, xpp, (xpp + mu * (1.0 - x + eps * x * x) * xp + x) / beta]

    def up(t, y):
        return y[0] - s["escape_up"]

    def down(t, y):
        return y[0] + s["escape_down"]

    def extremum(t, y):
        return y[1]

    up.terminal = True
    down.terminal = True
    sol = solve_ivp(rhs, [0.0, s["tau_max"]], [d, lam * d, lam * lam * d], method="LSODA",
                    rtol=s["rtol"], atol=s["rtol"] * 1e-2, events=[up, down, extremum])
    t_ext, y_ext = sol.t_events[2], sol.y_events[2]
    peaks = [(t, y[0]) for t, y in zip(t_ext, y_ext) if y[2] < 0]
    if not peaks:
        return (1 if sol.t_events[0].size else 0), float("nan")
    t_peak, height = peaks[0]
    mins = [t for t, y in zip(t_ext, y_ext) if y[2] > 0 and t > t_peak]
    t_down = sol.t_events[1][0] if sol.t_events[1].size else None
    if t_down is not None and (not mins or t_down < mins[0]):
        return -1, float(height)
    if mins or sol.t_events[0].size:
        return 1, float(height)
    return 0, float(height)


def _edge(a, b, mu, eps, s):
    """Bisect between a (falls away) and b (turns back); return the final bracket."""
    for _ in range(int(s["n_bisect"])):
        m = 0.5 * (a + b)
        if _first_excursion(m, mu, eps, s)[0] == -1:
            a = m
        else:
            b = m
    return a, b


def run(inputs, settings):
    mu, eps = float(inputs["mu"]), float(inputs["eps"])
    s = dict(settings)
    grid = np.geomspace(s["grid_lo"], s["grid_hi"], int(s["n_grid"]))
    down = [_first_excursion(float(b), mu, eps, s)[0] == -1 for b in grid]
    idx = [i for i, dn in enumerate(down) if dn]
    nan = float("nan")
    if not idx or idx[0] == 0 or idx[-1] == len(grid) - 1:
        return {"theta_stable": nan, "theta_unstable": nan, "height_stable": nan, "height_unstable": nan}
    i0, i1 = idx[0], idx[-1]
    a_s, b_s = _edge(float(grid[i0]), float(grid[i0 - 1]), mu, eps, s)  # stable: lower end
    a_u, b_u = _edge(float(grid[i1]), float(grid[i1 + 1]), mu, eps, s)  # unstable: upper end
    beta_s, beta_u = 0.5 * (a_s + b_s), 0.5 * (a_u + b_u)
    return {"theta_stable": float(beta_s ** -0.5), "theta_unstable": float(beta_u ** -0.5),
            "height_stable": _first_excursion(a_s, mu, eps, s)[1],
            "height_unstable": _first_excursion(a_u, mu, eps, s)[1]}
