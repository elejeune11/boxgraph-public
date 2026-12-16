# Appendix (p. 1531): S1 -3p-> S2 -2q-> S3 -r-> S4 forward; S2 -w-> S1, S3 -2v-> S2, S4 -3u-> S3 back.
# The channel starts in S1 at t = 0. P4 is the probability of the primed state S4 at time t (matrix
# exponential of the rate matrix); P4_ss its steady value by detailed balance along the chain.
import numpy as np
from scipy.linalg import expm


def run(inputs, settings):
    p, q, r = inputs["p"], inputs["q"], inputs["r"]
    u, v, w = inputs["u"], inputs["v"], inputs["w"]
    k = np.zeros((4, 4))  # k[i, j]: rate from state i to state j
    k[0, 1], k[1, 2], k[2, 3] = 3 * p, 2 * q, r
    k[1, 0], k[2, 1], k[3, 2] = w, 2 * v, 3 * u
    qm = k - np.diag(k.sum(axis=1))
    x = np.array([1.0, 0.0, 0.0, 0.0]) @ expm(qm * inputs["t"])
    w1 = 3 * p / w
    w2 = w1 * 2 * q / (2 * v)
    w3 = w2 * r / (3 * u)
    return {"P4": float(x[3]), "P4_ss": w3 / (1 + w1 + w2 + w3)}


def symbolic():
    import sympy as sp
    p, q, r, u, v, w = sp.symbols("p q r u v w", positive=True)
    w1 = 3 * p / w
    w2 = w1 * 2 * q / (2 * v)
    w3 = w2 * r / (3 * u)
    return {"P4_ss": w3 / (1 + w1 + w2 + w3)}
