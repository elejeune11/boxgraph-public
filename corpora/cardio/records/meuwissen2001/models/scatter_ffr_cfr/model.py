# Counts of points in the four cut-off quadrants and the Pearson r of a scatter of CFR against FFR.
import math


def run(inputs, settings):
    x = [float(v) for v in inputs["P"]["x"]]
    y = [float(v) for v in inputs["P"]["y"]]
    fc, cc = inputs["ffr_cut"], inputs["cfr_cut"]
    n = len(x)
    n_A = sum(1 for a, b in zip(x, y) if a < fc and b >= cc)
    n_B = sum(1 for a, b in zip(x, y) if a >= fc and b < cc)
    n_below = sum(1 for a, b in zip(x, y) if a < fc and b < cc)
    n_above = sum(1 for a, b in zip(x, y) if a >= fc and b >= cc)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    r = sxy / math.sqrt(sxx * syy)
    return {"n": float(n), "n_A": float(n_A), "n_B": float(n_B), "n_below": float(n_below),
            "n_above": float(n_above), "r": r}
