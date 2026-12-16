# Biot's surface wrinkling condition for the pre-stretched neo-Hookean half-space (p. 5):
# C and D of Eqs. 2.11-2.12 are singular when 1 + r + 3 r^2 - r^3 = 0; the real root.
import numpy as np


def run(inputs, settings):
    roots = np.roots([-1.0, 3.0, 1.0, 1.0])  # -r^3 + 3 r^2 + r + 1
    real = [z.real for z in roots if abs(z.imag) < 1e-12 and z.real > 0]
    return {"r_biot": float(max(real))}
