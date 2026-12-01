# Module polymerization velocity scaled by the free (G-) actin fraction (STAR Methods Eq. 15).
def run(inputs, settings):
    return {"vactin": inputs["vact"] * inputs["AG"] / inputs["Atot"]}


def symbolic():
    import sympy as sp
    vact, AG, Atot = sp.symbols("vact AG Atot", positive=True)
    return {"vactin": vact * AG / Atot}
