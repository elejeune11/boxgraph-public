# Least squares of A exp(-t/tau) to the current itself, unweighted and with no baseline, over t <= window_ms.
# The curve holds ln of the current relative to one of its points; the amplitude A is free, so that point is immaterial.
import math


def run(inputs, settings):
    pts = [(t, math.exp(y)) for t, y in zip(inputs["lnI"]["x"], inputs["lnI"]["y"]) if t <= settings["window_ms"] + 1e-9]

    def cost(log_tau):
        e = [math.exp(-t / math.exp(log_tau)) for t, _ in pts]
        A = sum(a * i for a, (_, i) in zip(e, pts)) / sum(a * a for a in e)
        return sum((A * a - i) ** 2 for a, (_, i) in zip(e, pts))

    grid = [math.log(0.1) + k * math.log(1e4) / 400 for k in range(401)]
    k = min(range(401), key=lambda j: cost(grid[j]))
    lo, hi = grid[max(k - 1, 0)], grid[min(k + 1, 400)]
    g = (math.sqrt(5) - 1) / 2
    for _ in range(80):
        a, b = hi - g * (hi - lo), lo + g * (hi - lo)
        if cost(a) < cost(b):
            hi = b
        else:
            lo = a
    return {"tau": math.exp((lo + hi) / 2)}
