# Voltage span between the first upward crossings of two levels (p_lo, p_hi, in percent) by an
# activation curve m(V) (a fraction), each crossing found by linear interpolation between the two
# curve points around it. None when the curve does not cross a level.


def _crossing(x, y, level):
    pts = sorted(zip(x, y))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y0 < level <= y1:
            return x0 + (level - y0) * (x1 - x0) / (y1 - y0)
    return None


def run(inputs, settings):
    x, y = inputs["m"]["x"], inputs["m"]["y"]
    lo = _crossing(x, y, inputs["p_lo"] / 100.0)
    hi = _crossing(x, y, inputs["p_hi"] / 100.0)
    if lo is None or hi is None:
        return {"dV": None}
    return {"dV": hi - lo}
