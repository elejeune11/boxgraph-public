KB_PN_NM_PER_K = 1.380649e-2  # Boltzmann constant in pN nm / K


def _line(x, y):
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    sxy = sum((a - mx) * (c - my) for a, c in zip(x, y))
    b = sxy / sxx
    return b, my - b * mx


def run(inputs, settings):
    b, a = _line(inputs["lnk"]["x"], inputs["lnk"]["y"])
    kT = KB_PN_NM_PER_K * inputs["T"]
    return {"xf": -kT * b, "b": b, "lnk0": a}
