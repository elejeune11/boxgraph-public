"""Needle buffer width = needle diameter minus the stated reduction (p. 8, in words), in um."""


def run(inputs, settings):
    return {"w_buffer": inputs["d_needle"] - inputs["delta_w"]}


def symbolic():
    import sympy as sp
    d_needle, delta_w = sp.symbols("d_needle delta_w", positive=True)
    return {"w_buffer": d_needle - delta_w}
