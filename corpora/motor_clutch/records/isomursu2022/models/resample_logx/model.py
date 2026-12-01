"""Interpolate a curve, linearly in log10 x, at the x values of a second curve."""
import math


def run(inputs, settings):
    xs, ys = inputs["curve"]["x"], inputs["curve"]["y"]
    pts = sorted(zip(xs, ys))
    out = []
    for x in inputs["at"]["x"]:
        lx = math.log10(x)
        y = None
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            l0, l1 = math.log10(x0), math.log10(x1)
            if l0 <= lx <= l1:
                y = y0 + (y1 - y0) * (lx - l0) / (l1 - l0)
                break
        if y is None:   # just outside the first curve's ends (within 0.02 decade): its end segment
            for (x0, y0), (x1, y1) in (pts[:2], pts[-2:]):
                l0, l1 = math.log10(x0), math.log10(x1)
                if min(abs(lx - l0), abs(lx - l1)) <= 0.02:
                    y = y0 + (y1 - y0) * (lx - l0) / (l1 - l0)
                    break
        out.append(y)
    return {"y": {"x": list(inputs["at"]["x"]), "y": out}}
