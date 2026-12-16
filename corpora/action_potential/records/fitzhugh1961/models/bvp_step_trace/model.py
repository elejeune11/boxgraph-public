# The BVP equations (Eqs. 1, 2) after a step of z at t = 0, starting from the resting
# singular point P of z = 0 ("a step of cathodal current ... applied to the resting BVP model,
# the phase point passes from P and approaches the limit cycle C", Fig. 2 middle).
# Returns x at the time positions of the curve `grid`, in the model's own time unit.
import numpy as np
from scipy.integrate import solve_ivp


def rest(a, b):
    roots = np.roots([1.0 / 3.0, 0.0, 1.0 / b - 1.0, -a / b])
    x1 = float(sorted(r.real for r in roots if abs(r.imag) < 1e-9)[0])
    return x1, (a - x1) / b


def run(inputs, settings):
    a, b, c, z = inputs["a"], inputs["b"], inputs["c"], inputs["z"]
    ts = np.array(inputs["grid"]["x"], float)
    order = np.argsort(ts)
    t_eval = np.clip(ts[order], 0.0, None)

    def f(t, s):
        x, y = s
        return [c * (y + x - x ** 3 / 3.0 + z), -(x - a + b * y) / c]

    sol = solve_ivp(f, [0.0, float(t_eval.max()) + 1e-9], list(rest(a, b)), method="RK45",
                    max_step=settings["max_step"], rtol=1e-10, atol=1e-12, t_eval=t_eval)
    x = np.empty_like(ts)
    x[order] = sol.y[0]
    return {"x": {"x": ts.tolist(), "y": x.tolist()}}
