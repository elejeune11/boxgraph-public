# n^p falls p times as fast as n after a step to a potential where n tends to 0, and the gating current
# follows dn/dt. tau_K is interpolated to the potentials of the gating data, never extrapolated.
def _at(c, v):
    """straight-line interpolation between neighbouring points; None outside them"""
    pts = sorted(zip(c["x"], c["y"]))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= v <= x1:
            return y0 + (v - x0) / (x1 - x0) * (y1 - y0)
    return None


def run(inputs, settings):
    x = list(inputs["at"]["x"])
    y = [_at(inputs["tau_K"], v) for v in x]
    return {"tau_g": {"x": x, "y": [None if q is None else inputs["p"] * q for q in y]}}
