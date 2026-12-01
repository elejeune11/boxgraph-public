def run(inputs, settings):
    # C_P^‡|delta=0 = rho/Kon: the p. 8 limit of infinite integrin density, rho(1 - delta)/Kon, equals
    # C_P^‡|delta=0 - delta rho/Kon (Delta C_P^‡ at C_I -> infinity). The p. 8 Delta C_P^‡ is then subtracted.
    i = inputs
    X = (1 + i["Kbind"]) * i["Kin"] * i["CI"]
    base = i["rho"] / i["Kon"]
    return {"CP": base - i["delta"] * base * X / (i["b"] + X)}


def symbolic():
    import sympy as sp
    rho, Kon, Kbind, Kin, b, CI = sp.symbols("rho Kon Kbind Kin b CI", positive=True)
    delta = sp.Symbol("delta", real=True)
    X = (1 + Kbind) * Kin * CI
    return {"CP": rho / Kon - delta * rho / Kon * X / (b + X)}
