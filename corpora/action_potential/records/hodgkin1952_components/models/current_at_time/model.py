# The value of a current record at time t0, by linear interpolation between its read points
# (exact when t0 is one of them). t0 outside the record's range is an error.
def run(inputs, settings):
    pts = sorted(zip(inputs["I"]["x"], inputs["I"]["y"]))
    t0 = inputs["t0"]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= t0 <= x1:
            if x1 == x0:
                return {"I0": y0}
            return {"I0": y0 + (t0 - x0) * (y1 - y0) / (x1 - x0)}
    for x, y in pts:
        if x == t0:
            return {"I0": y}
    raise ValueError("t0 outside the record")
