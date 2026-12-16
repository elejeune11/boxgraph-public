# Percent increase between the points at the lowest and highest x of a curve.


def run(inputs, settings):
    pts = sorted(zip(inputs["r"]["x"], inputs["r"]["y"]))
    lo, hi = pts[0][1], pts[-1][1]
    return {"increase": 100.0 * (hi / lo - 1.0)}
