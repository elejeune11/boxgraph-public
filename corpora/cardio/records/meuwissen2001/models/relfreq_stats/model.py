# Count, mean, sample SD and grouped median of one group's relative-frequency histogram, given the group n.
# The counts per bin are N f_i, not rounded, so n tests whether the read frequencies add up to 1.
import math


def run(inputs, settings):
    pts = sorted(zip([float(v) for v in inputs["H"]["x"]], [float(v) for v in inputs["H"]["y"]]))
    x = [p[0] for p in pts]
    c = [inputs["N"] * max(p[1], 0.0) for p in pts]
    n = sum(c)
    mean = sum(ci * xi for ci, xi in zip(c, x)) / n
    sd = math.sqrt(sum(ci * (xi - mean) ** 2 for ci, xi in zip(c, x)) / (n - 1))
    w = (x[-1] - x[0]) / (len(x) - 1)
    half, cum, median = n / 2.0, 0.0, x[-1]
    for xi, ci in zip(x, c):
        if ci > 0 and cum + ci >= half:
            median = (xi - w / 2) + (half - cum) / ci * w
            break
        cum += ci
    return {"n": n, "mean": mean, "sd": sd, "median": median}
