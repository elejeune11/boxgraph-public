"""SV = EDV - ESV."""


def run(inputs, settings):
    return {"SV": inputs["EDV"] - inputs["ESV"]}


def symbolic():
    import sympy as sp
    EDV, ESV = sp.symbols("EDV ESV", positive=True)
    return {"SV": EDV - ESV}
