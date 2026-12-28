def run(inputs, settings):
    return {"ratio": inputs["bound"] / inputs["reference"]}


def symbolic():
    import sympy as sp
    bound, reference = sp.symbols("bound reference", positive=True)
    return {"ratio": bound / reference}
