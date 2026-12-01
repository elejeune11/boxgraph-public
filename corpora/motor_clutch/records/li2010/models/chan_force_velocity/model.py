# vfilament = vu (1 - Fsubstrate/Fstall), as printed on p. 10 for Chan et al's model.


def run(inputs, settings):
    return {"vfilament": inputs["vu"] * (1.0 - inputs["Fsubstrate"] / inputs["Fstall"])}


def symbolic():
    import sympy as sp
    vu, Fsubstrate, Fstall = sp.symbols("vu Fsubstrate Fstall", positive=True)
    return {"vfilament": vu * (1 - Fsubstrate / Fstall)}
