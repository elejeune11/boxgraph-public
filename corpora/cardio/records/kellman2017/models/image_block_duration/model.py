def run(inputs, settings):
    return {"T_total": inputs["T_prep"] + inputs["TD"] + inputs["T_img"]}


def symbolic():
    import sympy as sp
    T_prep, TD, T_img = sp.symbols("T_prep TD T_img", nonnegative=True)
    return {"T_total": T_prep + TD + T_img}
