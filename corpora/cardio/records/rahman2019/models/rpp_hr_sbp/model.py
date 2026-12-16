def run(inputs, settings):
    h, s = inputs["HR"], inputs["SBP"]
    return {"RPP_rest": _at(h, 1) * _at(s, 1), "RPP_peak": _at(h, 4) * _at(s, 4)}


def _at(curve, x):
    # the value of a curve read off a categorical axis at category x
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 0.01:
            return yi
    raise ValueError(f"no point at category {x}")
