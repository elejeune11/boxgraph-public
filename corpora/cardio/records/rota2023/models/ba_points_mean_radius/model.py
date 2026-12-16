# Bland-Altman statistics and RMSE of the per-network differences between two methods, from the
# points of an agreement plot (x: reference method, y: the other method). Differences are taken
# as y - x, the plot's orientation (the paper does not say which order it used). Units: the port
# units throughout; biasSD is the sample standard deviation (n - 1).
import math


def run(inputs, settings):
    P = inputs["P"]
    d = [y - x for x, y in zip(P["x"], P["y"])]
    n = len(d)
    bias = sum(d) / n
    sd = math.sqrt(sum((v - bias) ** 2 for v in d) / (n - 1))
    rmse = math.sqrt(sum(v * v for v in d) / n)
    k = inputs["k"]
    return {"bias": bias, "sd": sd, "lo": bias - k * sd, "hi": bias + k * sd, "rmse": rmse, "n": float(n)}
