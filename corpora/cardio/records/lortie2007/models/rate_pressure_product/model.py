def run(inputs, settings):
    return {"RPP": inputs["HR"] * inputs["SBP"]}


def symbolic():
    import sympy as sp

    HR, SBP = sp.symbols("HR SBP", positive=True)
    return {"RPP": HR * SBP}
