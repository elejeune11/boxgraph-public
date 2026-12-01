# Two-bound-state catch bond (Huang et al. 2017, main text p. 4 and Table 1).
# Bound states 1 (weak) and 2 (strong); 0 is unbound. Rates kij(F) = k0ij exp(|F| xij / kBT),
# with the xij of the (-) end set for F < 0 and the (+) end set for F >= 0.
# The mean time to reach state 0 from bound state i solves A t = 1 with
#   A = [[k10 + k12, -k12], [-k21, k20 + k21]].
# Initial occupancy: weak and strong in equilibrium at binding, S1/S2 = k21/k12 at zero load
# (stated for the simulation, SI p. 17; the OT fit does not say).

import math


def rates(inputs, F):
    side = "m" if F < 0 else "p"
    f = abs(F)
    kT = inputs["kT"]
    return {ij: inputs[f"k{ij}_0"] * math.exp(f * inputs[f"x{ij}_{side}"] / kT) for ij in ("10", "12", "20", "21")}


def mean_lifetime(inputs, F):
    k = rates(inputs, F)
    a11, a12 = k["10"] + k["12"], -k["12"]
    a21, a22 = -k["21"], k["20"] + k["21"]
    det = a11 * a22 - a12 * a21
    t1 = (a22 - a12) / det
    t2 = (a11 - a21) / det
    p1 = inputs["k21_0"] / (inputs["k21_0"] + inputs["k12_0"])
    return p1 * t1 + (1.0 - p1) * t2


def run(inputs, settings):
    return {"tau": mean_lifetime(inputs, inputs["F"])}
