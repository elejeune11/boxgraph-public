# Ratio of a group's mean diameter to the reference group's (the mean of per-patient ratios to a fixed
# reference mean equals this ratio of means).


def run(inputs, settings):
    return {"r": inputs["D"] / inputs["D_ref"]}


def symbolic():
    import sympy as sp
    D, Dr = sp.symbols("D D_ref", positive=True)
    return {"r": D / Dr}
