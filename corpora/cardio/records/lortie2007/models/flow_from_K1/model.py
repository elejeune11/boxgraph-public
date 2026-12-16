import math


def _k1(a, b, f):
    return (1.0 - a * math.exp(-b / f)) * f


def run(inputs, settings):
    # K1(MBF) is increasing for 0 < a < 1: invert it by bisection on a wide bracket.
    a, b, k1 = inputs["a"], inputs["b"], inputs["K1"]
    lo, hi = 1e-9, 1e3
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if _k1(a, b, mid) < k1:
            lo = mid
        else:
            hi = mid
    return {"MBF": 0.5 * (lo + hi)}
