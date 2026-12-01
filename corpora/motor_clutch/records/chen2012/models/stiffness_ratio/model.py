def run(inputs, settings):
    # `bar` (the bar's index in the figure) locates the value only; it does not enter it
    return {"rel": inputs["k_up"] / inputs["k_down"]}


def symbolic():
    import sympy as sp
    k_up, k_down, bar = sp.symbols("k_up k_down bar", positive=True)
    return {"rel": k_up / k_down}
