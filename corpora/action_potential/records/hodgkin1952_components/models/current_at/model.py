# The value of a curve at V0, by linear interpolation between its read points (exact when V0
# is one of them). V0 outside the curve's range is an error.
def run(inputs, settings):
    pts = sorted(zip(inputs["I"]["x"], inputs["I"]["y"]))
    v0 = inputs["V0"]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= v0 <= x1:
            if x1 == x0:
                return {"I0": y0}
            return {"I0": y0 + (v0 - x0) * (y1 - y0) / (x1 - x0)}
    for x, y in pts:
        if x == v0:
            return {"I0": y}
    raise ValueError("V0 outside the curve")
