def run(inputs, settings):
    return {"FMI": inputs["dy"] / inputs["L"]}


def symbolic():
    import sympy as sp
    dy, L = sp.symbols("dy L", positive=True)
    return {"FMI": dy / L}
