# One cell of Table 1: the value of each column at cell number `row`.
COLS = ["gleak", "gNa", "gKd", "VT", "gM", "tau_max"]


def run(inputs, settings):
    row = float(settings.get("row", 1))
    out = {}
    for c in COLS:
        xs, ys = inputs[c]["x"], inputs[c]["y"]
        out[c] = next(y for x, y in zip(xs, ys) if abs(x - row) < 1e-9)
    return out
