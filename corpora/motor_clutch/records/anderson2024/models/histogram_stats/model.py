import math


def run(inputs, settings):
    v = [float(a) for a in inputs["counts"]["x"]]
    c = [max(0.0, float(b)) for b in inputs["counts"]["y"]]
    n = sum(c)
    m = sum(ci * vi for ci, vi in zip(c, v)) / n
    var = sum(ci * (vi - m) ** 2 for ci, vi in zip(c, v)) / (n - 1)
    return {"n": n, "mean": -m, "sem": math.sqrt(var / n)}
