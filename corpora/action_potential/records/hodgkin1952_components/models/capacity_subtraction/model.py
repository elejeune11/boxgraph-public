# X* = X - C at each time of the printed corrected curve; X and C by linear interpolation
# between their read points. Times outside either record's range are left out.
def _interp(pts, t):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= t <= x1:
            return y0 if x1 == x0 else y0 + (t - x0) * (y1 - y0) / (x1 - x0)
    for x, y in pts:
        if x == t:
            return y
    return None


def run(inputs, settings):
    X = sorted(zip(inputs["X"]["x"], inputs["X"]["y"]))
    C = sorted(zip(inputs["C"]["x"], inputs["C"]["y"]))
    xs, ys = [], []
    for t in sorted(inputs["at"]["x"]):
        a, c = _interp(X, t), _interp(C, t)
        if a is None or c is None:
            continue
        xs.append(t)
        ys.append(a - c)
    return {"Xs": {"x": xs, "y": ys}}
