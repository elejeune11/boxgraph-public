# Eq. S8: kmod = k*mod (AG/Atot)^4.


def run(inputs, settings):
    return {"kmod": inputs["kmod_max"] * (inputs["AG"] / inputs["Atot"]) ** 4}


def symbolic():
    import sympy as sp
    kmod_max, AG, Atot = sp.symbols("kmod_max AG Atot", positive=True)
    return {"kmod": kmod_max * (AG / Atot) ** 4}
