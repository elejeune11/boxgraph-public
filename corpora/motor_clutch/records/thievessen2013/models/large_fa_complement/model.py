# The size classes of Fig. 5 D and 6 D (<0.25, 0.25-3.00, >3.00 um2) partition the FA of a cell,
# so per cell the three fractions sum to 100%, and so do their means over cells. Units: percent.


def run(inputs, settings):
    return {"large": 100.0 - inputs["nascent"] - inputs["midsized"]}


def symbolic():
    import sympy as sp
    nascent, midsized = sp.symbols("nascent midsized", real=True)
    return {"large": 100 - nascent - midsized}
