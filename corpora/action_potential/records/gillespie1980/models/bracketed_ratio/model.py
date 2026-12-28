# The 'bracketing' procedure (pp. 11 and 14): a record is compared with the controls taken before and after it.


def run(inputs, settings):
    return {"ratio": inputs["I"] / ((inputs["before"] + inputs["after"]) / 2)}


def symbolic():
    import sympy as sp
    I, before, after = sp.symbols("I before after", positive=True)
    return {"ratio": 2 * I / (before + after)}
