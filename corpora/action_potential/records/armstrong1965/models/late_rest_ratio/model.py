def run(inputs, settings):
    return {"ratio": inputs["g_late"] / inputs["g_rest"]}


def symbolic():
    import sympy as sp
    g_late, g_rest = sp.symbols("g_late g_rest", positive=True)
    return {"ratio": g_late / g_rest}
