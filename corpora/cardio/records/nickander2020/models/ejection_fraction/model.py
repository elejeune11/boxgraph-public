"""EF[%] = 100 SV / EDV."""


def run(inputs, settings):
    return {"EF": 100.0 * inputs["SV"] / inputs["EDV"]}


def symbolic():
    import sympy as sp
    SV, EDV = sp.symbols("SV EDV", positive=True)
    return {"EF": 100 * SV / EDV}
