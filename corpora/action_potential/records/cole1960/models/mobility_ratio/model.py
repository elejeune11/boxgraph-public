def run(inputs, settings):
    return {"ratio": inputs["u"] / inputs["u_water"]}


def symbolic():
    import sympy as sp
    u, u_water = sp.symbols("u u_water", positive=True)
    return {"ratio": u / u_water}
