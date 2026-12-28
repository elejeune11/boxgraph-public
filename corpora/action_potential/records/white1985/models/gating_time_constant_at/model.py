def _at(c, v):
    """straight-line interpolation between neighbouring points; None outside them"""
    pts = sorted(zip(c["x"], c["y"]))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= v <= x1:
            return y0 + (v - x0) / (x1 - x0) * (y1 - y0)
    return None


def run(inputs, settings):
    return {"tau_g": _at(inputs["tau"], inputs["V"])}
