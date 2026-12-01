# Eq. S7: vp = v*p AG/Atot. AG and Atot in the same unit (um).


def run(inputs, settings):
    return {"vp": inputs["vp_max"] * inputs["AG"] / inputs["Atot"]}


def symbolic():
    import sympy as sp
    vp_max, AG, Atot = sp.symbols("vp_max AG Atot", positive=True)
    return {"vp": vp_max * AG / Atot}
