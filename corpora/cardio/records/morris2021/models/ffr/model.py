# The paper does not write FFR out; Table 1 gives it beside hyperaemic Pa and Pd, as the usual Pd/Pa (ref. 1).
def run(inputs, settings):
    return {"FFR": inputs["Pd"] / inputs["Pa"]}


def symbolic():
    import sympy as sp
    Pd, Pa = sp.symbols("Pd Pa", positive=True)
    return {"FFR": Pd / Pa}
