def run(inputs, settings):
    return {"L": inputs["turns"] * inputs["rise"]}


def symbolic():
    import sympy as sp
    turns, rise = sp.symbols("turns rise", positive=True)
    return {"L": turns * rise}
