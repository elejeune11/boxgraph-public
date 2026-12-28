import math


def fit(t, y, y0, lo, hi, n):
    """y0 + (yinf - y0)(1 - exp(-t/tau)): for each tau the best yinf is linear; tau by a logarithmic grid refined 5 times."""
    a, b = math.log(lo), math.log(hi)
    best = None
    for _ in range(6):
        grid = [a + (b - a) * k / (n - 1) for k in range(n)]
        for g in grid:
            f = [1.0 - math.exp(-u / math.exp(g)) for u in t]
            ff = sum(v * v for v in f)
            d = sum(v * (w - y0) for v, w in zip(f, y)) / ff
            e = sum((w - y0 - d * v) ** 2 for v, w in zip(f, y))
            if best is None or e < best[0]:
                best = (e, g, y0 + d)
        step = (b - a) / (n - 1)
        a, b = best[1] - 2 * step, best[1] + 2 * step
    return math.exp(best[1]), best[2]


def run(inputs, settings):
    out = []
    for k in range(1, 6):
        c = inputs["I%d" % k]
        z = [y for x, y in zip(c["x"], c["y"]) if abs(x) < 1e-9]
        q = [(x, y) for x, y in zip(c["x"], c["y"]) if abs(x) >= 1e-9]
        t = fit([x for x, _ in q], [y for _, y in q], sum(z) / len(z), settings["tau_min_ms"], settings["tau_max_ms"], settings["n_grid"])[0]
        out.append((inputs["K%d" % k], t))
    out.sort()
    return {"tau": {"x": [a for a, _ in out], "y": [b for _, b in out]}}
