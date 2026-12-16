# Single-channel model 3 (Table 1, Fig. 2): C1 <-> C2 <-> C3 <-> O, with C2 -> I (rate g) and O -> I (rate f).
# Rates are the Fig. 2 line fits: k = A exp(q V / (RT/F)), A in 1/s, V and RT/F in mV.
# A burst is the run of openings before the channel reaches I (p. 9): I is made absorbing, and
# the mean number of openings, the mean time from first opening to I, the mean open time
# 1/(d + f), and the mean closed time between openings within a burst (from C3 to O,
# given that O is reached before I) follow from the absorbing chain.
import numpy as np


def _rates(inp):
    V, k = inp["V"], inp["RT_F"]
    return {r: inp["A_" + r] * np.exp(inp["q_" + r] * V / k) for r in "abcdfg"}


def run(inputs, settings):
    k = _rates(inputs)
    a, b, c, d, f, g = (k[r] for r in "abcdfg")
    # transient states C1, C2, C3, O; I absorbing
    Q = np.array([
        [-a, a, 0.0, 0.0],
        [b, -(a + b + g), a, 0.0],
        [0.0, b, -(b + c), c],
        [0.0, 0.0, d, -(d + f)],
    ])
    N = np.linalg.inv(-Q)  # expected time in each state before absorption
    n_open = N[3, 3] * (d + f)          # visits to O, starting in O
    burst = N[3].sum() * 1e3            # ms from first opening to I
    t_open = 1e3 / (d + f)
    # closed intervals within a burst: start in C3, O absorbing (target) and I absorbing (lost)
    Qc = np.array([[-a, a, 0.0], [b, -(a + b + g), a], [0.0, b, -(b + c)]])
    Nc = np.linalg.inv(-Qc)
    p_reach = Nc[2, 2] * c                       # probability of reaching O from C3 before I
    # mean time to O conditioned on reaching it: E[T 1{O}] / P(O) = (Nc @ Nc)[2,2] c / P(O)
    t_closed = (Nc @ Nc)[2, 2] * c / p_reach * 1e3
    return {"n_burst": float(n_open), "burst": float(burst), "t_open": float(t_open), "t_closed": float(t_closed)}
