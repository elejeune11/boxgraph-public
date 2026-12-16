import math


def _lookup(curve, x):
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) <= 1e-9 * max(1.0, abs(x)):
            return yi
    raise ValueError(f"no value at x = {x}")


def run(inputs, settings):
    t0 = _lookup(inputs["t0_table"], inputs["x"])
    return {"t": -math.log(1.0 - inputs["level"] ** (1.0 / inputs["p"])) - t0}
