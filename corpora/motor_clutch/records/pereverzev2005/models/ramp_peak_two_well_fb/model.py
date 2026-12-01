# Variant of the Fig. 5 caption off-rate with fb in the slow rate, k2rup exp(f/fb):
# k(f) = [exp(fbeta/f12) k1rup + exp(f/f12) k2rup exp(f/fb)] / [exp(fbeta/f12) + exp(f/f12)].
# Density and peak as in ramp_peak_two_well (trapezoid integral on a grid of step df).
import math


def rate(f, q):
    w = 1.0 / (1.0 + math.exp(min((f - q["fbeta"]) / q["f12"], 700.0)))
    return w * q["k1rup"] + (1.0 - w) * q["k2rup"] * math.exp(min(f / q["fb"], 700.0))


def run(inputs, settings):
    r, f0 = inputs["r"], inputs["f0"]
    df = float(settings.get("df", 0.01))
    n = int(round((float(settings.get("f_top", 400.0)) - f0) / df)) + 1
    p, H, prev = [], 0.0, None
    for i in range(n):
        f = f0 + i * df
        k = rate(f, inputs)
        if prev is not None:
            H += 0.5 * (k + prev) * df / r
        prev = k
        p.append(k / r * math.exp(-H) if H < 700 else 0.0)
    idx = None
    for i in range(n - 2, 0, -1):
        if p[i] > p[i - 1] and p[i] >= p[i + 1] and p[i] > 0:
            idx = i
            break
    if idx is None:
        return {"fpeak": f0 + df * max(range(n), key=lambda j: p[j])}
    a, b, c = p[idx - 1], p[idx], p[idx + 1]
    den = a - 2 * b + c
    return {"fpeak": f0 + (idx + (0.5 * (a - c) / den if den != 0 else 0.0)) * df}
