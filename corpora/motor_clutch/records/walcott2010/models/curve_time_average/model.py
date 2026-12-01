# Time average of a curve v(t) over its read span, by the trapezoid rule.


def run(inputs, settings):
    pts = sorted(zip(inputs["v"]["x"], inputs["v"]["y"]))
    if len(pts) == 1:
        return {"zeta0": pts[0][1]}
    area = sum((x1 - x0) * (y0 + y1) / 2.0 for (x0, y0), (x1, y1) in zip(pts, pts[1:]))
    return {"zeta0": area / (pts[-1][0] - pts[0][0])}
