# The paper's curves were drawn by eye; here the points are joined by straight lines instead.


def _cross(c, level=0.5):
    pts = sorted(zip(c["x"], c["y"]))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y0 < level <= y1:
            return x0 + (level - y0) / (y1 - y0) * (x1 - x0)
    return None


def run(inputs, settings):
    return {"V_f": _cross(inputs["f"]), "V_Q": _cross(inputs["Q"])}
