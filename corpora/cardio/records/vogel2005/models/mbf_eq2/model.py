"""Eq. 2: MBF = rBV * beta / rho_T. Ports: rBV in ml/ml, beta in 1/min, rho_T in g/ml -> MBF in ml/min/g."""


def run(inputs, settings):
    return {"MBF": inputs["rBV"] * inputs["beta"] / inputs["rhoT"]}


def symbolic():
    import sympy as sp
    rBV, beta, rhoT = sp.symbols("rBV beta rhoT", positive=True)
    return {"MBF": rBV * beta / rhoT}
