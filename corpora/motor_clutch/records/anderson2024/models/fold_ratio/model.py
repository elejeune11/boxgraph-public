def _bar(curve, k):
    return [y for x, y in zip(curve["x"], curve["y"]) if round(float(x)) == int(k)][0]


def run(inputs, settings):
    c = _bar(inputs["rmc"], settings["control"])
    t = _bar(inputs["rmc"], settings["treated"])
    return {"fold": c / t}
