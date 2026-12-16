# Model 3 (Table 1, Fig. 2 rates) over one record: the number of openings (C3 -> O transitions).
# States (s, k): s in C1 C2 C3 O I, k = openings so far (0..n_max, n_max absorbing for "n_max or more").
# Start in (C1, 0); P(n) = total probability at count n at the end of the record.
import numpy as np
from scipy.linalg import expm


def run(inputs, settings):
    V, kT = inputs["V"], inputs["RT_F"]
    a, b, c, d, f, g = (inputs["A_" + r] * np.exp(inputs["q_" + r] * V / kT) for r in "abcdfg")
    i = inputs["i"]
    T = inputs["t_record"] * 1e-3
    K = int(settings.get("n_max", 30))
    n = int(round(inputs["n"]))
    S = 5
    # within-count transitions (C3 -> O excluded; it moves to the next count)
    Q0 = np.array([
        [-a, a, 0, 0, 0],
        [b, -(a + b + g), a, 0, g],
        [0, b, -(b + c), 0, 0],
        [0, 0, d, -(d + f), f],
        [0, i, 0, 0, -i],
    ], dtype=float)
    N = S * (K + 1)
    Q = np.zeros((N, N))
    for k in range(K + 1):
        Q[k * S:(k + 1) * S, k * S:(k + 1) * S] = Q0
        if k < K:
            Q[k * S + 2, (k + 1) * S + 3] = c
        else:
            Q[k * S + 2, k * S + 3] = c  # at the cap C3 -> O stays at count K
    # the C3 diagonal of Q0 already contains -c, so every row sums to zero
    p0 = np.zeros(N)
    p0[0] = 1.0
    pT = p0 @ expm(Q * T)
    if n > K:
        return {"P_n": 0.0}
    return {"P_n": float(pT[n * S:(n + 1) * S].sum())}
