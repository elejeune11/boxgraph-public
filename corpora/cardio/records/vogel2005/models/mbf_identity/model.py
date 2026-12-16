# The in vivo claim of Figs. 4 and 5: MCE gives the myocardial blood flow PET gives in the same region.


def run(inputs, settings):
    return {"MBF": inputs["MBF_PET"]}


def symbolic():
    import sympy as sp
    return {"MBF": sp.Symbol("MBF_PET")}
