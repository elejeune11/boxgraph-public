# V(p): linear interpolation of a curve V(plasticity) in log10(plasticity); None outside the curve.
import math


def run(inputs, settings):
    xs = inputs["C"]["x"]
    ys = inputs["C"]["y"]
    pts = sorted((math.log10(x), y) for x, y in zip(xs, ys) if x > 0)
    lp = math.log10(inputs["p"])
    if not pts or lp < pts[0][0] or lp > pts[-1][0]:
        return {"V": None}
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= lp <= x1:
            if x1 == x0:
                return {"V": y0}
            return {"V": y0 + (y1 - y0) * (lp - x0) / (x1 - x0)}
    return {"V": pts[-1][1]}
