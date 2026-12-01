# t(L): the first time at which a falling curve S(t) reaches the level L, by linear
# interpolation of S in log10(t); None if the curve does not cross L.
import math


def run(inputs, settings):
    pts = sorted((math.log10(x), y) for x, y in zip(inputs["C"]["x"], inputs["C"]["y"]) if x > 0)
    level = inputs["L"]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if (y0 - level) * (y1 - level) <= 0 and y0 != y1:
            return {"t": 10 ** (x0 + (x1 - x0) * (level - y0) / (y1 - y0))}
    return {"t": None}
