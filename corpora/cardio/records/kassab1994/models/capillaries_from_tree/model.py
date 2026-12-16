def run(inputs, settings):
    return {"Ncap": sum(inputs[f"C{i}"] * inputs[f"N{i}"] for i in range(1, 5))}


def symbolic():
    import sympy as sp
    C = sp.symbols("C1:5", nonnegative=True)
    N = sp.symbols("N1:5", positive=True)
    return {"Ncap": sum(c * n for c, n in zip(C, N))}
