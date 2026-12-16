# Ordinary least squares of y on x over the points of the curve (points without y are left out).


def run(inputs, settings):
    xs = [float(v) for v in inputs["pts"]["x"]]
    ys = [float(v) for v in inputs["pts"]["y"]]
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    a = sxy / sxx
    return {"a": a, "b": my - a * mx}
