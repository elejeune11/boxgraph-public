# Aromatic residues of the cuff: the Tyr side chains of the filter plus the pore-helix Trp
# residues of every subunit.


def run(inputs, settings):
    return {"N": inputs["N_Tyr"] + inputs["n"] * inputs["N_Trp"]}


def symbolic():
    import sympy as sp
    N_Tyr, n, N_Trp = sp.symbols("N_Tyr n N_Trp", positive=True)
    return {"N": N_Tyr + n * N_Trp}
