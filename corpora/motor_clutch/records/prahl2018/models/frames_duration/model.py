# T = N dt (N frames at interval dt; the paper's bracketed durations).


def run(inputs, settings):
    return {"T": inputs["N"] * inputs["dt"]}


def symbolic():
    import sympy as sp
    N, dt = sp.symbols("N dt", positive=True)
    return {"T": N * dt}
