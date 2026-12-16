# The stable limit cycle C of the BVP equations (Eqs. 1, 2) for a constant z: integrated from the
# resting point P of z = 0 for t_settle, then over two more periods' worth of time; returns y
# where the orbit crosses the asked x on the chosen branch (upper: moving right, the impulse's
# return across the top; lower: moving left), averaged over the crossings found.
import numpy as np
from scipy.integrate import solve_ivp


def _rest(a, b):
    roots = np.roots([1.0 / 3.0, 0.0, 1.0 / b - 1.0, -a / b])
    x1 = float(sorted(r.real for r in roots if abs(r.imag) < 1e-9)[0])
    return x1, (a - x1) / b


def run(inputs, settings):
    a, b, c, z, xv = inputs["a"], inputs["b"], inputs["c"], inputs["z"], inputs["x"]

    def f(t, s):
        x, y = s
        return [c * (y + x - x ** 3 / 3.0 + z), -(x - a + b * y) / c]

    t0 = float(settings["t_settle"])
    sol = solve_ivp(f, [0.0, t0 + 40.0], list(_rest(a, b)), method="RK45", max_step=settings["max_step"],
                    rtol=1e-9, atol=1e-11)
    keep = sol.t >= t0
    x, y = sol.y[0][keep], sol.y[1][keep]
    want = 1 if settings["branch"] == "upper" else -1
    ys = []
    for i in range(len(x) - 1):
        if (x[i] - xv) * (x[i + 1] - xv) <= 0 and x[i] != x[i + 1] and np.sign(x[i + 1] - x[i]) == want:
            w = (xv - x[i]) / (x[i + 1] - x[i])
            ys.append(y[i] + w * (y[i + 1] - y[i]))
    if not ys:
        raise ValueError(f"the limit cycle does not cross x = {xv} on the {settings['branch']} branch")
    return {"y": float(np.mean(ys))}
