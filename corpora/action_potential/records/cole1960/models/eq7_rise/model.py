import math


def _lookup(curve, x):
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) <= 1e-9 * max(1.0, abs(x)):
            return yi
    raise ValueError(f"no value at x = {x}")


def run(inputs, settings):
    k = _lookup(inputs["ratio_table"], inputs["x"])
    return {"I": (1.0 - math.exp(-inputs["t"] * k)) ** inputs["x"]}
