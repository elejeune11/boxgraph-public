def run(inputs, settings):
    c = inputs["MR"]
    r, p, h = _at(c, 1), _at(c, 4), _at(c, 5)
    return {"MR_rest": r, "MR_peak": p, "MR_hyp": h, "dMR_ex": r - p, "dMR_hyp": r - h}


def _at(curve, x):
    # the value of a curve read off a categorical axis at category x
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 0.01:
            return yi
    raise ValueError(f"no point at category {x}")
