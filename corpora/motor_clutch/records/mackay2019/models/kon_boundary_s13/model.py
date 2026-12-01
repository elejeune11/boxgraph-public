def run(inputs, settings):
    i = inputs
    CK = i["CI"] * i["Kin"]
    return {"Kon": i["b"] * i["delta"] / (i["phi"] * (i["b"] + CK + i["ratio"] * i["L"] * CK))}


def symbolic():
    import sympy as sp
    ratio, b, delta, phi, CI, Kin, L = sp.symbols("ratio b delta phi CI Kin L", positive=True)
    CK = CI * Kin
    return {"Kon": b * delta / (phi * (b + CK + ratio * L * CK))}
