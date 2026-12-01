# Fig. 5 caption off-rate, as printed (fb is listed among the parameters but does not appear in it):
# k(f) = [exp(fbeta/f12) k1rup + exp(f/f12) k2rup] / [exp(fbeta/f12) + exp(f/f12)].
# Rupture-force density under f = f0 + r t: p(f) = k(f)/r exp(-int_f0^f k(f')/r df'), the integral by the
# trapezoid rule on a grid of step df. Output: the highest-force local maximum of p(f), else the global one.
import math


def rate(f, q):
    # written with a logistic weight to avoid overflow: w = 1/(1 + exp((f - fbeta)/f12))
    w = 1.0 / (1.0 + math.exp(min((f - q["fbeta"]) / q["f12"], 700.0)))
    return w * q["k1rup"] + (1.0 - w) * q["k2rup"]


def peak(q, r, f0, df, f_top, k_of_f):
    n = int(round((f_top - f0) / df)) + 1
    p, H, prev = [], 0.0, None
    for i in range(n):
        f = f0 + i * df
        k = k_of_f(f, q)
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
        return f0 + df * max(range(n), key=lambda j: p[j])
    a, b, c = p[idx - 1], p[idx], p[idx + 1]
    den = a - 2 * b + c
    return f0 + (idx + (0.5 * (a - c) / den if den != 0 else 0.0)) * df


def run(inputs, settings):
    return {"fpeak": peak(inputs, inputs["r"], inputs["f0"], float(settings.get("df", 0.01)),
                          float(settings.get("f_top", 400.0)), rate)}
