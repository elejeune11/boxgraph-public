# Degrees of freedom of a likelihood-ratio test: difference in free parameters times number of data sets.
def run(inputs, settings):
    return {"df": (inputs["k_general"] - inputs["k_sub"]) * inputs["n_sets"]}


def symbolic():
    import sympy as sp
    kg, ks, n = sp.symbols("k_general k_sub n_sets", positive=True)
    return {"df": (kg - ks) * n}
