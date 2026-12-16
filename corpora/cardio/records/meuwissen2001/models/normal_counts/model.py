# A normal curve scaled to counts per bin, with the n, mean and sample SD of the histogram's bars.
import math


def run(inputs, settings):
    x = [float(v) for v in inputs["H"]["x"]]
    c = [float(round(v)) for v in inputs["H"]["y"]]
    n = sum(c)
    mean = sum(ci * xi for ci, xi in zip(c, x)) / n
    sd = math.sqrt(sum(ci * (xi - mean) ** 2 for ci, xi in zip(c, x)) / (n - 1))
    xs = sorted(x)
    w = (xs[-1] - xs[0]) / (len(xs) - 1)
    at = [float(v) for v in inputs["X"]["x"]]
    y = [n * w / (sd * math.sqrt(2 * math.pi)) * math.exp(-((t - mean) ** 2) / (2 * sd ** 2)) for t in at]
    return {"y": {"x": at, "y": y}}
