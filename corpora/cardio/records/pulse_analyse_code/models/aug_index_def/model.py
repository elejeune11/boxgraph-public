# Port (our code) of the augmentation indices of archive/PulseAnalyse10.m, calc_stiffness_inds,
# lines 1757-1758: AI = 100 (P(p2pk) - P(p1in)) / (P(s) - P(f1)), AP = P(p2pk) - P(p1in).
# (PulseAnalyse.m lines 1105, 1110 and 1113 are the same.)


def run(inputs, settings):
    ap = inputs["P2pk"] - inputs["P1in"]
    return {"AI": 100.0 * ap / (inputs["Ps"] - inputs["Pf1"]), "AP": ap}


def symbolic():
    import sympy as sp
    P2pk, P1in, Ps, Pf1 = sp.symbols("P2pk P1in Ps Pf1", real=True)
    return {"AI": 100 * (P2pk - P1in) / (Ps - Pf1), "AP": P2pk - P1in}
