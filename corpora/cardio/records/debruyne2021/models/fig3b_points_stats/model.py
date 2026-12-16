# Pearson r and least-squares line of MRRThermo - CFRDoppl on FFR, from the points of Fig. 3B. The points come as a curve: x = fractional_flow_reserve, y = mrr_minus_cfvr, one point per artery as read.
import math


def _line(x, y):
    """Pearson r and the ordinary least-squares line of y on x."""
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    b = sxy / sxx
    return sxy / math.sqrt(sxx * syy), my - b * mx, b, mx, my


def run(inputs, settings):
    x, y = inputs["P"]["x"], inputs["P"]["y"]
    r, a, b, mx, my = _line(x, y)
    return {"r": r, "a": a, "b": b}
