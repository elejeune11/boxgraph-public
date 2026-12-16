import math


def run(inputs, settings):
    r, n, q = inputs["r"], inputs["n"], inputs["q"]
    z = math.atanh(r)
    se = 1.0 / math.sqrt(n - 3.0)
    return {"lo": math.tanh(z - q * se), "hi": math.tanh(z + q * se)}
