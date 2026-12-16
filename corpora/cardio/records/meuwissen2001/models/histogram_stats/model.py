# Count, mean and sample SD of a histogram given as bar heights (whole counts) at the bin midpoints.
import math


def run(inputs, settings):
    x = [float(v) for v in inputs["H"]["x"]]
    c = [float(round(v)) for v in inputs["H"]["y"]]
    n = sum(c)
    mean = sum(ci * xi for ci, xi in zip(c, x)) / n
    var = sum(ci * (xi - mean) ** 2 for ci, xi in zip(c, x)) / (n - 1)
    return {"n": n, "mean": mean, "sd": math.sqrt(var)}
