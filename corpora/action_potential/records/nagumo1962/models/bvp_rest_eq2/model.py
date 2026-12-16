# The resting state of Nagumo et al.'s Eq. 2 under a constant J: setting du/dt = dw/dt = 0 gives
# w = -J - (u - u^3/3) from the first equation and b w = a - u from the second. Eliminating w:
# u^3/3 - u - J = (a - u)/b, i.e. u^3/3 + (1/b - 1) u - (a/b + J) = 0, one real root for 0 < b < 1
# (conditions 3). A helper model: it states Eq. 2 at rest so that the paper's statement that Eq. 2
# is FitzHugh's BVP model can be tested.
import numpy as np


def run(inputs, settings):
    a, b, J = inputs["a"], inputs["b"], inputs["J"]
    roots = np.roots([1.0 / 3.0, 0.0, 1.0 / b - 1.0, -(a / b + J)])
    real = sorted(r.real for r in roots if abs(r.imag) < 1e-9)
    if len(real) != 1:
        raise ValueError(f"Eq. 2 has {len(real)} resting states")
    u = float(real[0])
    return {"u": u, "w": -J - (u - u ** 3 / 3.0)}
