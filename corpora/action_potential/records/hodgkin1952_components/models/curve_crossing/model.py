# The potential where two current-voltage curves meet. I2 is interpolated linearly onto the
# V positions of I1 that lie within I2's range; the first sign change of I1 - I2 is located by
# linear interpolation. If the two never change sign over the common range (curves that only
# meet at its end), the difference is extrapolated linearly from the two points nearest to zero.
def _interp(xs, ys, x):
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + t * (ys[i + 1] - ys[i])
    return None


def run(inputs, settings):
    a, b = inputs["I1"], inputs["I2"]
    pa = sorted(zip(a["x"], a["y"]))
    pb = sorted(zip(b["x"], b["y"]))
    xb, yb = [p[0] for p in pb], [p[1] for p in pb]
    d = []
    for x, y in pa:
        y2 = _interp(xb, yb, x)
        if y2 is not None:
            d.append((x, y - y2))
    if len(d) < 2:
        raise ValueError("the curves share fewer than two V positions")
    for (x0, d0), (x1, d1) in zip(d, d[1:]):
        if d0 == 0:
            return {"V_cross": x0}
        if d0 * d1 < 0:
            return {"V_cross": x0 - d0 * (x1 - x0) / (d1 - d0)}
    if d[-1][1] == 0:
        return {"V_cross": d[-1][0]}
    i = 0 if abs(d[0][1]) < abs(d[-1][1]) else len(d) - 2
    (x0, d0), (x1, d1) = d[i], d[i + 1]
    return {"V_cross": x0 - d0 * (x1 - x0) / (d1 - d0)}
