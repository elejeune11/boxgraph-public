def run(inputs, settings):
    return {"n_cores": inputs["n_nodes"] * inputs["cores_per_node"]}


def symbolic():
    import sympy as sp
    n, c = sp.symbols("n_nodes cores_per_node", positive=True)
    return {"n_cores": n * c}
