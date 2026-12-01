def run(inputs, settings):
    return {"ratio": inputs["ka"] / inputs["kb"]}


def symbolic():
    import sympy as sp
    ka, kb = sp.symbols("ka kb", positive=True)
    return {"ratio": ka / kb}
