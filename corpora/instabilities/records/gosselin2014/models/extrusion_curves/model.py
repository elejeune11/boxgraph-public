# The simulation of extrusion_elastica_rft (Eqs. 2-5, backward Euler at dt = 0.1 l/U, uniform
# curvature kappa0 imposed at tU/l = 1), returned as whole time histories instead of peak values:
# the dimensionless extrusion force C0 l^2/B (Fig. 4a), the dimensionless bending energy K l/B
# (Fig. 4b) and the dimensionless curvature at the base kappa(s = 0) l (Fig. 6).
# Before t0 the beam is straight: C0 = t, K = 0, kappa(0) = 0.
# Each history is interpolated linearly onto the x positions of the curve passed as `at_*`
# (the printed curve it is compared with).
import importlib.util
from pathlib import Path

import numpy as np


def _load():
    p = Path(__file__).parent.parent / "extrusion_elastica_rft" / "model.py"
    spec = importlib.util.spec_from_file_location("gosselin2014_extrusion_elastica_rft", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def histories(kappa0, zeta_ratio, settings):
    """Time, force, energy and base curvature of one simulation."""
    sim = _load()
    base = []
    orig = sim.solve_bvp

    def solve_and_keep(*a, **k):  # the base curvature of each accepted step's solution
        sol = orig(*a, **k)
        if sol.success:
            base.append(float(sol.y[1, 0]))
        return sol

    sim.solve_bvp = solve_and_keep
    dt = float(settings.get("dt", 0.1))
    t0 = float(settings.get("t0", 1.0))
    times, forces, energies = sim.simulate(kappa0, zeta_ratio, dt, t0, float(settings.get("t_max", 20.0)),
                                           float(settings.get("tol", 1e-4)), int(settings.get("n_init", 41)))
    kb = np.array([kappa0] + base[: len(times) - 1])
    pre = np.arange(0.0, t0, dt)
    T = np.concatenate([pre, times])
    return T, np.concatenate([pre, forces]), np.concatenate([0 * pre, energies]), np.concatenate([0 * pre, kb])


def _at(T, Y, curve):
    xs = [float(v) for v in curve["x"]]
    return {"x": xs, "y": [float(np.interp(v, T, Y)) if T[0] <= v <= T[-1] else None for v in xs]}


def run(inputs, settings):
    T, F, K, kb = histories(float(inputs["kappa0"]), float(inputs["zeta_ratio"]), settings)
    out = {}
    if "at_F" in inputs:
        out["F"] = _at(T, F, inputs["at_F"])
    if "at_K" in inputs:
        out["K"] = _at(T, K, inputs["at_K"])
    if "at_kappa" in inputs:
        # kappa_sign: the sign convention of the plotted curvature (not stated in the paper; the
        # model's kappa = d theta/ds with theta measured from x towards y, and kappa0 > 0)
        out["kappa_base"] = _at(T, float(settings.get("kappa_sign", 1.0)) * kb, inputs["at_kappa"])
    return out
