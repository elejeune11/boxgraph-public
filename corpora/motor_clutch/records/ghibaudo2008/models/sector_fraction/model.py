"""Bins are read at their centres x; the bin width is the median spacing of the centres. The part
of each bin inside [-w/2, w/2] counts in proportion (counts spread evenly within a bin)."""


def run(inputs, settings):
    xs, ys = inputs["n"]["x"], inputs["n"]["y"]
    pairs = sorted(zip(xs, ys))
    xs = [p[0] for p in pairs]
    ys = [max(p[1], 0.0) for p in pairs]
    d = sorted(b - a for a, b in zip(xs, xs[1:]))
    width = d[len(d) // 2]
    h, half = width / 2.0, inputs["w"] / 2.0
    inside = 0.0
    for x, y in zip(xs, ys):
        overlap = max(0.0, min(x + h, half) - max(x - h, -half))
        inside += y * overlap / width
    return {"f": 100.0 * inside / sum(ys)}
