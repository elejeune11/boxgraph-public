# Bayes factor B12 = [p(M1|xo)/p(M2|xo)] [p(M2)/p(M1)], the priors taken from a plotted model prior
# (a curve over column index) at the columns i1 (model 1) and i2 (model 2).


def _at(curve, k):
    for x, y in zip(curve["x"], curve["y"]):
        if abs(x - k) < 1e-9:
            return y
    raise ValueError(f"no plotted prior at column {k}")


def run(inputs, settings):
    p1 = _at(inputs["prior"], float(settings["i1"]))
    p2 = _at(inputs["prior"], float(settings["i2"]))
    return {"B": inputs["post1"] / inputs["post2"] * p2 / p1}
