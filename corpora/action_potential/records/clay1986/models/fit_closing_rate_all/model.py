# Unweighted least squares in tau^-1, as plotted, over the pooled points. For a given K_D the best tau_0^-1 is linear.
import math


def run(inputs, settings):
    pts = [p for k in ("C8312", "C8313", "C8314", "C8119", "C8167") for p in zip(inputs[k]["x"], inputs[k]["y"])]

    def best(log_KD):
        s = [1 / (1 + K / math.exp(log_KD)) for K, _ in pts]
        r0 = sum(a * r for a, (_, r) in zip(s, pts)) / sum(a * a for a in s)
        return sum((r0 * a - r) ** 2 for a, (_, r) in zip(s, pts)), r0

    grid = [k * math.log(1e4) / 400 for k in range(401)]  # K_D from 1 mM to 10 M
    k = min(range(401), key=lambda j: best(grid[j])[0])
    lo, hi = grid[max(k - 1, 0)], grid[min(k + 1, 400)]
    g = (math.sqrt(5) - 1) / 2
    for _ in range(80):
        a, b = hi - g * (hi - lo), lo + g * (hi - lo)
        if best(a)[0] < best(b)[0]:
            hi = b
        else:
            lo = a
    x = (lo + hi) / 2
    return {"rate0": best(x)[1], "KD": math.exp(x)}
