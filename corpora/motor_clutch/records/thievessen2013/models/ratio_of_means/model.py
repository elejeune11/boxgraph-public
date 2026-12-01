# Ratio of the mean growth rate to the mean local flow of one set of FA. Units: g and v in um/min,
# r dimensionless. The mean of per-FA ratios (Fig. 8 F) differs from this by the covariance terms.


def run(inputs, settings):
    return {"r": inputs["g"] / inputs["v"]}


def symbolic():
    import sympy as sp
    g, v = sp.symbols("g v", positive=True)
    return {"r": g / v}
