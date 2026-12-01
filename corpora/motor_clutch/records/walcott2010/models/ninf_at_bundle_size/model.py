# The curve's value at x = N0 (exact point, or linear interpolation between the neighbouring points).


def run(inputs, settings):
    x0 = float(settings.get("N0", 7))
    pts = sorted(zip(inputs["n"]["x"], inputs["n"]["y"]))
    for x, y in pts:
        if abs(x - x0) < 1e-9:
            return {"n_inf": y}
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if xa < x0 < xb:
            return {"n_inf": ya + (yb - ya) * (x0 - xa) / (xb - xa)}
    raise ValueError(f"N0 = {x0} is outside the curve")
