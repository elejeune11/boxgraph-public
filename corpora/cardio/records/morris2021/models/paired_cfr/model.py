def _pair(*curves):
    """Values of several curves at the x values they share (case numbers), in x order."""
    maps = [dict(zip(c["x"], c["y"])) for c in curves]
    xs = sorted(set.intersection(*(set(m) for m in maps)))
    return xs, [[m[x] for x in xs] for m in maps]

import statistics


def run(inputs, settings):
    xs, (a, b) = _pair(inputs["A"], inputs["B"])
    d = [p - q for p, q in zip(a, b)]
    r = statistics.correlation(a, b)
    return {"delta": statistics.mean(d), "sd": statistics.stdev(d), "r2": r * r, "r": r}
