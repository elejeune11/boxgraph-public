# One transition rate of the two-bound-state catch bond (Huang et al. 2017, p. 4; drawn in Fig. S6):
# kij(F) = k0ij exp(|F| xij / kBT), xij of the (-) end set for F < 0 and of the (+) end set for F >= 0
# (the same convention as catch_bond_two_state).
import math


def run(inputs, settings):
    F = inputs["F"]
    x = inputs["x_m"] if F < 0 else inputs["x_p"]
    return {"k": inputs["k0"] * math.exp(abs(F) * x / inputs["kT"])}
