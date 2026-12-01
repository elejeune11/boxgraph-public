"""An association constant in M^-1 as a volume per molecule pair: K / N_A (1 L = 1e24 nm^3)."""

N_A = 6.02214076e23


def run(inputs, settings):
    return {"K_vol": inputs["K"] * 1e24 / N_A}     # (L/mol) -> nm^3


def symbolic():
    import sympy as sp
    K = sp.symbols("K", positive=True)
    return {"K_vol": K * sp.Float(1e24) / sp.Float(N_A)}
