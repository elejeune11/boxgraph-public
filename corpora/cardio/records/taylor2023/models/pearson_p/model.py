import math

from scipy import stats


# t test of r = 0 with n - 2 degrees of freedom, two-tailed.
def run(inputs, settings):
    r, n = inputs["r"], inputs["n"]
    t = r * math.sqrt(n - 2) / math.sqrt(1 - r * r)
    return {"p": float(2 * stats.t.sf(abs(t), n - 2))}
