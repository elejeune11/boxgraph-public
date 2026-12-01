# tD = xa xts / D; nm^2 / (nm^2/s) = s, returned in ps.
def run(inputs, settings):
    return {"tD": inputs["xaxts"] / inputs["D"] * 1e12}


def symbolic():
    import sympy as sp
    xaxts, D = sp.symbols("xaxts D", positive=True)
    return {"tD": xaxts / D * 10**12}
