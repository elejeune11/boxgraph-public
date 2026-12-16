# Mean and SD over the cells of one class, one column of Table 1 per input curve.
# ddof = 1 is the sample SD; the paper does not say which SD it printed.
import math

COLS = ["gleak", "gNa", "gKd", "VT", "gM", "tau_max"]


def run(inputs, settings):
    ddof = settings.get("ddof", 1)
    out = {}
    n = None
    for c in COLS:
        y = list(inputs[c]["y"])
        k = len(y)
        n = k if n is None else n
        mean = sum(y) / k
        sd = math.sqrt(sum((v - mean) ** 2 for v in y) / (k - ddof))
        out["mean_" + c] = mean
        out["sd_" + c] = sd
    out["n"] = float(n)
    return out
