# SI Eq. 42 on values corrected for a constant label offset c (percent):
# true = read - c; ratio = 100 * (DM - c) / (D - c); plotted ratio = ratio + c.


def _at(curve, x):
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 1e-9:
            return yi
    return None


def run(inputs, settings):
    dm, d, c = inputs["EV_DM"], inputs["EV_D"], inputs["offset"]
    xs, ys = [], []
    for x, y in zip(dm["x"], dm["y"]):
        yd = _at(d, x)
        if yd is None:
            continue
        xs.append(x)
        ys.append(100.0 * (y - c) / (yd - c) + c)
    return {"ratio": {"x": xs, "y": ys}}
