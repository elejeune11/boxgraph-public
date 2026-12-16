# Cact = a * D0^b, D0 as a number in um, Cact in dyn/cm (Fig. 3 caption, Table 1).


def run(inputs, settings):
    return {"Cact": inputs["a"] * inputs["D0"] ** inputs["b"]}


def symbolic():
    import sympy as sp
    D0, a, b = sp.symbols("D0 a b", positive=True)
    return {"Cact": a * D0 ** b}
