# Channel numbers at fixed channel densities: N_b = N_a * A_b / A_a, for Na+ and K+ channels.


def run(inputs, settings):
    f = inputs["A_b"] / inputs["A_a"]
    return {"N_Na_b": inputs["N_Na_a"] * f, "N_K_b": inputs["N_K_a"] * f}


def symbolic():
    import sympy as sp
    NNa, NK, Aa, Ab = sp.symbols("N_Na_a N_K_a A_a A_b", positive=True)
    return {"N_Na_b": NNa * Ab / Aa, "N_K_b": NK * Ab / Aa}
