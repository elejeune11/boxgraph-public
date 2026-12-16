# Rheobase of the BVP model (Eqs. 1, 2): the step of z, applied at t = 0 to the system at rest
# (the singular point P for z = 0), just large enough in magnitude to give an impulse.
# "Impulse" means the phase point crosses to the excited (left) side, x < x_excited; the
# threshold is a sharp quasi-threshold, so the value does not depend on the exact x_excited.
# The step amplitude is found by bisection between z_hi (no impulse) and z_lo (impulse).
import numpy as np
from scipy.integrate import solve_ivp


def rest(a, b):
    roots = np.roots([1.0 / 3.0, 0.0, 1.0 / b - 1.0, -a / b])
    x1 = float(sorted(r.real for r in roots if abs(r.imag) < 1e-9)[0])
    return x1, (a - x1) / b


def min_x(a, b, c, z, x0, y0, t_max, max_step):
    def f(t, s):
        x, y = s
        return [c * (y + x - x ** 3 / 3.0 + z), -(x - a + b * y) / c]
    sol = solve_ivp(f, [0.0, t_max], [x0, y0], method="RK45", max_step=max_step, rtol=1e-10, atol=1e-12)
    return float(sol.y[0].min())


def run(inputs, settings):
    a, b, c = inputs["a"], inputs["b"], inputs["c"]
    x0, y0 = rest(a, b)
    lo, hi = settings["z_lo"], settings["z_hi"]
    t_max, ms, xe = settings["t_max"], settings["max_step"], settings["x_excited"]
    if min_x(a, b, c, lo, x0, y0, t_max, ms) >= xe or min_x(a, b, c, hi, x0, y0, t_max, ms) < xe:
        raise ValueError("the bisection bracket does not contain the rheobase")
    while hi - lo > settings["tol"]:
        mid = 0.5 * (lo + hi)
        if min_x(a, b, c, mid, x0, y0, t_max, ms) < xe:
            lo = mid
        else:
            hi = mid
    return {"z_rh": 0.5 * (lo + hi)}
