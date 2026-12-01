def _bar(curve, k):
    return [y for x, y in zip(curve["x"], curve["y"]) if round(float(x)) == int(k)][0]


def run(inputs, settings):
    c = _bar(inputs["y"], settings["control"])
    t = _bar(inputs["y"], settings["treated"])
    return {"pct": 100.0 * (1.0 - t / c)}
