# The paper's argument (pp. 8, 13): a constant current `excess` per cent above rheobase
# re-excites the axon as soon as its threshold has fallen to (1 + excess/100) times the
# normal threshold, i.e. when the excitability (normal threshold / threshold, in per cent)
# first reaches 100/(1 + excess/100). The repetition frequency is then 1/t* (t* in ms -> 1000/t*).
# The crossing is found by linear interpolation between consecutive points of the recovery curve.


def run(inputs, settings):
    xs, ys = inputs["E"]["x"], inputs["E"]["y"]
    pts = sorted(zip(xs, ys))
    level = 100.0 / (1.0 + inputs["excess"] / 100.0)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y0 < level <= y1:
            t = x0 + (level - y0) * (x1 - x0) / (y1 - y0)
            return {"f": 1000.0 / t}
    raise ValueError("the recovery curve never reaches the required excitability")
