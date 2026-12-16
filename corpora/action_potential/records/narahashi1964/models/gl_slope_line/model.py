# Least-squares slope of IL (mA/cm^2) against EM (mV); x 1000 for mmho/cm^2.


def run(inputs, settings):
    xs, ys = inputs["IL"]["x"], inputs["IL"]["y"]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    s = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return {"gL": 1000.0 * s}
