def run(inputs, settings):
    c = inputs["PE"]
    return {"PE_rest": _at(c, 1), "PE_hyp": _at(c, 2), "PE_ex": _at(c, 3)}


def _at(curve, x):
    # the value of a curve read off a categorical axis at category x
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 0.01:
            return yi
    raise ValueError(f"no point at category {x}")
