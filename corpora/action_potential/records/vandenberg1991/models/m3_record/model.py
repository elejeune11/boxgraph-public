# Single-channel model 3 (Table 1, Fig. 2) over one record of fixed length, starting in C1 (p. 5).
# States C1, C2, C3, O, I; C2 <-> I by g and i, O -> I by f. Rates: k = A exp(q V/(RT/F)); i is
# taken voltage independent (the paper gives only its total size).
# Mean openings per record = integral over the record of the flux C3 -> O.
# P(at least one opening) = probability of reaching O within the record with O absorbing.
import numpy as np
from scipy.linalg import expm


def run(inputs, settings):
    V, kT = inputs["V"], inputs["RT_F"]
    a, b, c, d, f, g = (inputs["A_" + r] * np.exp(inputs["q_" + r] * V / kT) for r in "abcdfg")
    i = inputs["i"]
    T = inputs["t_record"] * 1e-3
    # full chain: C1 C2 C3 O I
    Q = np.array([
        [-a, a, 0, 0, 0],
        [b, -(a + b + g), a, 0, g],
        [0, b, -(b + c), c, 0],
        [0, 0, d, -(d + f), f],
        [0, i, 0, 0, -i],
    ], dtype=float)
    # integral of exp(Q t) over [0, T] from the block-matrix exponential
    n = Q.shape[0]
    M = np.zeros((2 * n, 2 * n))
    M[:n, :n] = Q
    M[:n, n:] = np.eye(n)
    E = expm(M * T)
    integ = E[:n, n:]
    p0 = np.zeros(n)
    p0[0] = 1.0
    occ = p0 @ integ                  # expected time in each state over the record
    n_open = c * occ[2]
    # first latency: O absorbing
    Qa = Q.copy()
    Qa[3, :] = 0.0
    p_first = (p0 @ expm(Qa * T))[3]
    return {"n_record": float(n_open), "n_nonblank": float(n_open / p_first)}
