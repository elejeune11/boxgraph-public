# Fig. 4 legend: INa = (Isea - Ichol) x f, at the times of Isea; Ichol is interpolated linearly
# onto them, and a time outside the stretch where Ichol was read gets no value (None).
def _interp(pts, t):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= t <= x1:
            return y0 if x1 == x0 else y0 + (t - x0) * (y1 - y0) / (x1 - x0)
    for x, y in pts:
        if x == t:
            return y
    return None


def run(inputs, settings):
    ch = sorted(zip(inputs["Ichol"]["x"], inputs["Ichol"]["y"]))
    xs, ys = [], []
    for t, i in zip(inputs["Isea"]["x"], inputs["Isea"]["y"]):
        c = _interp(ch, t)
        xs.append(t)
        ys.append(None if c is None else (i - c) * inputs["f"])
    return {"INa": {"x": xs, "y": ys}}
