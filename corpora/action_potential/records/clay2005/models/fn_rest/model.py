# The resting state of Eq. 11 (p. 79) under a constant stimulus: dV/dt = dW/dt = 0 gives W = V/b and
#   V^3 - (1 + a) V^2 + (a + 1/b) V - I = 0,   I = -I_stim as in fn_train (question q_stim_sign).
# A helper model: it states Eq. 11 at rest so that the paper's statement that Eq. 11 is the model of FitzHugh and of Nagumo et
# al. can be tested. V and W are solved in Eq. 11's own variables. u and w are the same state measured from the inflection point
# (V0, W0) of the cubic, in the units that give the cubic the form u - u^3/3 (the paper does not print this change of variables):
#   V0 = (1 + a)/3,  W0 = -V0 (V0 - 1)(V0 - a),  D = (1 - a + a^2)/3 (the slope there),  s = sqrt(D/3)
# Eq. 11 has one resting state for every I when b D < 1; outside that the model gives no value if there are three.
import math

import numpy as np


def run(inputs, settings):
    a, b, I = inputs["a"], inputs["b"], inputs["I"]
    roots = np.roots([1.0, -(1.0 + a), a + 1.0 / b, -I])
    real = [float(r.real) for r in roots if abs(r.imag) < 1e-9]
    if len(real) != 1:
        return {"V": None, "W": None, "u": None, "w": None}
    V = real[0]
    W = V / b
    V0 = (1.0 + a) / 3.0
    W0 = -V0 * (V0 - 1.0) * (V0 - a)
    D = (1.0 - a + a * a) / 3.0
    s = math.sqrt(D / 3.0)
    return {"V": V, "W": W, "u": (V0 - V) / s, "w": (W - W0) / (D * s)}
