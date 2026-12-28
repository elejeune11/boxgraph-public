# A concentration-cell potential at unchanged concentrations is proportional to the absolute
# temperature: E2 = E1 (T2 + T0)/(T1 + T0), with T1 and T2 in degC.

T0 = 273.15  # K at 0 degC


def run(inputs, settings):
    return {"E2": inputs["E1"] * (inputs["T2"] + T0) / (inputs["T1"] + T0)}


def symbolic():
    import sympy as sp
    E1 = sp.symbols("E1", positive=True)
    T1, T2 = sp.symbols("T1 T2", real=True)
    return {"E2": E1 * (T2 + 273.15) / (T1 + 273.15)}
