# C(t) = A(t) - r B(t) at the times of A; B is interpolated linearly onto them (times of A outside
# the range of B are left out).
def _interp(xs, ys, x):
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            if xs[i + 1] == xs[i]:
                return ys[i]
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + t * (ys[i + 1] - ys[i])
    return None


def run(inputs, settings):
    a, b, r = inputs["A"], inputs["B"], inputs["r"]
    pb = sorted(zip(b["x"], b["y"]))
    xb, yb = [p[0] for p in pb], [p[1] for p in pb]
    xs, ys = [], []
    for x, y in sorted(zip(a["x"], a["y"])):
        yB = _interp(xb, yb, x)
        if yB is not None:
            xs.append(x)
            ys.append(y - r * yB)
    return {"C": {"x": xs, "y": ys}}
