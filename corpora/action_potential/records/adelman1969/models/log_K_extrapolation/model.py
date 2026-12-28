# Least-squares line of tau_h on log10 [Ko], solved for the [Ko] that gives the K-free tau_h.
# The paper does not say how its line was drawn; least squares is the reader's choice (q_fig6_line).
import math


def run(inputs, settings):
    x = [math.log10(k) for k in inputs["tau"]["x"]]
    y = list(inputs["tau"]["y"])
    mx, my = sum(x) / len(x), sum(y) / len(y)
    b = sum((u - mx) * (v - my) for u, v in zip(x, y)) / sum((u - mx) ** 2 for u in x)
    return {"Ks": 10.0 ** (mx + (inputs["tau_free"] - my) / b)}
