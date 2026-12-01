def run(inputs, settings):
    i = inputs
    return {"Ainf": i["h"] ** 2 * (i["CP"] / i["rho"] - (1 - i["delta"]) / i["Kon"])}


def symbolic():
    import sympy as sp
    h, CP, rho, Kon = sp.symbols("h CP rho Kon", positive=True)
    delta = sp.Symbol("delta", real=True)
    return {"Ainf": h ** 2 * (CP / rho - (1 - delta) / Kon)}
