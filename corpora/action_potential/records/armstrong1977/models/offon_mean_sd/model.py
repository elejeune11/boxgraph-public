import math

# The paper does not say whether its SD divides by n or n - 1; the sample SD (n - 1) is used.


def run(inputs, settings):
    ys = list(inputs["r"]["y"])
    n = len(ys)
    mean = sum(ys) / n
    var = sum((y - mean) ** 2 for y in ys) / (n - 1)
    return {"excess": 100.0 * (mean - 1.0), "sd": 100.0 * math.sqrt(var)}
