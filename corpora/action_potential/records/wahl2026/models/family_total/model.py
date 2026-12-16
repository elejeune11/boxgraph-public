KEYS = ("c_IM", "c_IM_INaP", "c_IM_Ih", "c_IM_IA", "c_base", "c_unknown")


def run(inputs, settings):
    return {"total": sum(inputs[k] for k in KEYS)}


def symbolic():
    import sympy as sp
    syms = sp.symbols(" ".join(KEYS), positive=True)
    return {"total": sum(syms)}
