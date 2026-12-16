# Least-squares slope of current against potential; mA/cm^2 per mV = 1000 mS/cm^2.


def run(inputs, settings):
    xs = list(inputs["I"]["x"])
    ys = list(inputs["I"]["y"])
    n = len(xs)
    if n < 2:
        raise ValueError("need at least two leak points")
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return {"g": 1000.0 * sxy / sxx}
