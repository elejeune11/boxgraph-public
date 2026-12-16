# Scheme I (p. 5) generalized to n independent and identical transitions, integrated as a
# sequential Markov scheme (not by the closed form), started with every channel in C1.
import numpy as np
from scipy.linalg import expm


def run(inputs, settings):
    n = int(round(inputs["n"]))
    a, b = inputs["alpha"], inputs["beta"]  # 1/s
    t = inputs["t"] * 1e-3  # ms -> s
    # states 0..n: number of transitions made; state n is O
    Q = np.zeros((n + 1, n + 1))
    for j in range(n):
        Q[j, j + 1] = (n - j) * a
        Q[j + 1, j] = (j + 1) * b
    Q -= np.diag(Q.sum(axis=1))
    p0 = np.zeros(n + 1)
    p0[0] = 1.0
    p = p0 @ expm(Q * t)
    po_eq = (a / (a + b)) ** n  # Eq. 3: equilibrium Po of n independent transitions
    return {"Po_rel": float(p[n] / po_eq)}
