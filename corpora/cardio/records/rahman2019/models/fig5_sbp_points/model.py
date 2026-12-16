def run(inputs, settings):
    c = inputs["SBP"]
    return {"SBP_rest": _at(c, 1), "SBP_peak": _at(c, 4)}


def _at(curve, x):
    # the value of a curve read off a categorical axis at category x
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 0.01:
            return yi
    raise ValueError(f"no point at category {x}")
