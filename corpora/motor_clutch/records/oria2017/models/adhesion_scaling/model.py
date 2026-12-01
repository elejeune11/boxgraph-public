# Linear scaling of the model adhesion-size parameter onto adhesion length with the 100-nm reference
# (Methods p. 8). Our reading of the words: the extremes of the 100-nm model curve map onto the extremes
# of the 100-nm measurements.


def run(inputs, settings):
    P = inputs["ref_model"]["y"]
    L = inputs["ref_data"]["y"]
    pmin, pmax = min(P), max(P)
    lmin, lmax = min(L), max(L)
    m = inputs["model"]
    s = (lmax - lmin) / (pmax - pmin) if pmax > pmin else float("nan")
    return {"length": {"x": list(m["x"]), "y": [lmin + (p - pmin) * s for p in m["y"]]}}
