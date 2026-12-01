# Module nucleation rate scaled by the fourth power of the free (G-) actin fraction (STAR Methods Eq. 16).
def run(inputs, settings):
    return {"knuc": inputs["knuc0"] * (inputs["AG"] / inputs["Atot"]) ** 4}


def symbolic():
    import sympy as sp
    knuc0, AG, Atot = sp.symbols("knuc0 AG Atot", positive=True)
    return {"knuc": knuc0 * (AG / Atot) ** 4}
