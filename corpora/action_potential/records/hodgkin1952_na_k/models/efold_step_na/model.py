import math


def run(inputs, settings):
    # depolarization is negative V, so g rises as V falls: the slope of ln g on V is negative
    xs = inputs["g"]["x"]
    ys = [math.log(y) for y in inputs["g"]["y"]]
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return {"dV": -1.0 / slope}
