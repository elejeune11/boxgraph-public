# shift = t_cross(HH) - t_cross(revised), ms.


def run(inputs, settings):
    if inputs["t_hh"] is None or inputs["t_rev"] is None:
        return {"shift": None}
    return {"shift": inputs["t_hh"] - inputs["t_rev"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("t_hh t_rev", real=True)
    return {"shift": a - b}
