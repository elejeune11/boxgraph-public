# Unweighted least-squares line y = a x + b over all cells. All cells of a dose group share its x, so
# the fit over the individual points equals the fit over the group means weighted by the group sizes:
# a = sum n (x - xbar)(ybar_g - ybar) / sum n (x - xbar)^2, b = ybar - a xbar, with n-weighted means.
# (The scatter of the cells about their group mean does not change a or b.)


def run(inputs, settings):
    E, n = inputs["E"], inputs["n"]
    nmap = {round(float(x), 9): float(y) for x, y in zip(n["x"], n["y"])}
    pts = []
    for x, y in zip(E["x"], E["y"]):
        k = round(float(x), 9)
        if y is None or k not in nmap:
            raise ValueError(f"no mean or no cell count at dose {x}")
        pts.append((float(x), float(y), nmap[k]))
    W = sum(w for _, _, w in pts)
    xb = sum(w * x for x, _, w in pts) / W
    yb = sum(w * y for _, y, w in pts) / W
    sxx = sum(w * (x - xb) ** 2 for x, _, w in pts)
    sxy = sum(w * (x - xb) * (y - yb) for x, y, w in pts)
    a = sxy / sxx
    return {"a": a, "b": yb - a * xb}
