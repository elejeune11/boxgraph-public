"""p. 4 in words: a mutation on one subunit removes one of the n ways the toxin can bind;
with one wild-type subunit left, the affinity is 1/n of the wild-type's: K = n K_wt."""


def run(inputs, settings):
    return {"K": inputs["n"] * inputs["Kwt"]}


def symbolic():
    import sympy as sp

    n, Kwt = sp.symbols("n Kwt", positive=True)
    return {"K": n * Kwt}
