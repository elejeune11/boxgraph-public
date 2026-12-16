def run(inputs, settings):
    return {"T_cycle": inputs["T_AIF"] + inputs["n"] * inputs["T_slice"]}


def symbolic():
    import sympy as sp
    T_AIF, T_slice, n = sp.symbols("T_AIF T_slice n", positive=True)
    return {"T_cycle": T_AIF + n * T_slice}
