# Survival S(t) of the two-bound-state catch bond (Huang et al. 2017) at a fixed load f in one direction:
# the probability that a bond formed at t = 0 has not reached the unbound state 0 by time t.
# Bound states 1 (weak) and 2 (strong); rates kij = k0ij exp(f xij / kBT) with the xij of the load's
# direction. Start: weak/strong in zero-load equilibrium, P1/P2 = k021/k012 (the convention of
# catch_bond_two_state). S(t) = 1^T exp(-A t) p0 with A = [[k10 + k12, -k21], [-k12, k20 + k21]].
import math


def run(inputs, settings):
    f, t, kT = inputs["f"], inputs["t"], inputs["kT"]
    k = {ij: inputs[f"k{ij}_0"] * math.exp(f * inputs[f"x{ij}"] / kT) for ij in ("10", "12", "20", "21")}
    a, b = k["10"] + k["12"], -k["21"]
    c, d = -k["12"], k["20"] + k["21"]
    p1 = inputs["k21_0"] / (inputs["k21_0"] + inputs["k12_0"])
    p0 = (p1, 1.0 - p1)
    # eigenvalues of the 2x2 matrix A (real and positive for these rates)
    tr, det = a + d, a * d - b * c
    disc = math.sqrt(max(tr * tr / 4 - det, 0.0))
    l1, l2 = tr / 2 + disc, tr / 2 - disc
    if abs(l1 - l2) < 1e-12:
        raise ValueError("repeated eigenvalue")
    # exp(-A t) = (e1 (A - l2 I) - e2 (A - l1 I)) / (l1 - l2), with ei = exp(-li t)
    e1, e2 = math.exp(-l1 * t), math.exp(-l2 * t)
    m = [[(e1 * (a - l2) - e2 * (a - l1)) / (l1 - l2), (e1 - e2) * b / (l1 - l2)],
         [(e1 - e2) * c / (l1 - l2), (e1 * (d - l2) - e2 * (d - l1)) / (l1 - l2)]]
    S = sum(m[i][0] * p0[0] + m[i][1] * p0[1] for i in range(2))
    return {"S": S}
