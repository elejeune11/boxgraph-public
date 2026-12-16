def run(inputs, settings):
    return {"dP": inputs["Pa"] - inputs["Pd"]}


def symbolic():
    import sympy as sp
    Pa, Pd = sp.symbols("Pa Pd", positive=True)
    return {"dP": Pa - Pd}
