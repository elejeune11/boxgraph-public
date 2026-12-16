# SI Eq. 42: EV_ratio = EV_DM / EV_D, at every Delta t where both curves have a value.
# Ports are in percent, so the ratio is multiplied by 100 to stay in percent.


def _at(curve, x):
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 1e-9:
            return yi
    return None


def run(inputs, settings):
    dm, d = inputs["EV_DM"], inputs["EV_D"]
    xs, ys = [], []
    for x, y in zip(dm["x"], dm["y"]):
        yd = _at(d, x)
        if yd is None:
            continue
        xs.append(x)
        ys.append(100.0 * y / yd)
    return {"ratio": {"x": xs, "y": ys}}
