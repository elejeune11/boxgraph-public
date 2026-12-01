# Eq. 1: Nmc = nmotor / nclutch.


def run(inputs, settings):
    return {"Nmc": inputs["nmotor"] / inputs["nclutch"]}


def symbolic():
    import sympy as sp
    nmotor, nclutch = sp.symbols("nmotor nclutch", positive=True)
    return {"Nmc": nmotor / nclutch}
