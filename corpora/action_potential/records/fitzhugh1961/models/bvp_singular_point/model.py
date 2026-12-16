# The singular point P = (x1, y1) of the BVP equations: the intersection of the nullclines
# Eq. 4, y = -x + x^3/3 - z, and Eq. 5, y = (a - x)/b. Eliminating y gives the cubic
# x^3/3 + (1/b - 1) x - (a/b + z) = 0, which for 0 < b < 1 has exactly one real root.
import numpy as np


def run(inputs, settings):
    a, b, z = inputs["a"], inputs["b"], inputs["z"]
    roots = np.roots([1.0 / 3.0, 0.0, 1.0 / b - 1.0, -(a / b + z)])
    real = sorted(r.real for r in roots if abs(r.imag) < 1e-9)
    if len(real) != 1:
        raise ValueError(f"the nullclines meet {len(real)} times")
    x1 = float(real[0])
    return {"x1": x1, "y1": (a - x1) / b}
