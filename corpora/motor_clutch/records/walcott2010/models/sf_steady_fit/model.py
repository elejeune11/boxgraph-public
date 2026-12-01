# n = exp(-alpha (N - 1)^beta), alpha = A (B + 1/ktotau)^p; ktotau = 0 gives alpha = 0 (p < 0), n = 1.
import math


def run(inputs, settings):
    N, k, A, B, p, beta = (inputs[s] for s in ("N", "ktotau", "A", "B", "p", "beta"))
    alpha = 0.0 if k == 0 else A * (B + 1.0 / k) ** p
    return {"nsf": math.exp(-alpha * (N - 1.0) ** beta)}
