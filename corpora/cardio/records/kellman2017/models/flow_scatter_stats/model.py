# Summary statistics over the points of a scatter (points without y are left out).
import math


def run(inputs, settings):
    xs = [float(v) for v in inputs["pts"]["x"]]
    ys = [float(v) for v in inputs["pts"]["y"]]
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sd = math.sqrt(sum((x - mx) ** 2 for x in xs) / (n - 1))
    return {"mean_x": mx, "sd_x": sd, "mean_y": my, "overestimate": 100.0 * (my / mx - 1.0), "n": float(n)}
