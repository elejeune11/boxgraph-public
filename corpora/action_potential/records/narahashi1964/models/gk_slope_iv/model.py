# Least-squares slope of IK (mA/cm^2) against EM (mV) over the points with EM >= E_lo;
# mA/cm^2 per mV is mho/cm^2, so x 1000 for mmho/cm^2.


def _slope(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def run(inputs, settings):
    pts = [(x, y) for x, y in zip(inputs["IK"]["x"], inputs["IK"]["y"]) if x >= inputs["E_lo"]]
    return {"gK": 1000.0 * _slope([p[0] for p in pts], [p[1] for p in pts])}
