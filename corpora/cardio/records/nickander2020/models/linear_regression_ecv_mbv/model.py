"""Least-squares lines both ways and R2 of a set of (ECV, MBV) points."""


def run(inputs, settings):
    x = list(inputs["pts"]["x"])  # ECV, %
    y = list(inputs["pts"]["y"])  # MBV, %
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    b_mbv = sxy / sxx
    b_ecv = sxy / syy
    return {
        "R2": sxy * sxy / (sxx * syy),
        "b_ecv": b_ecv,
        "a_ecv": mx - b_ecv * my,
        "b_mbv": b_mbv,
        "a_mbv": my - b_mbv * mx,
    }
