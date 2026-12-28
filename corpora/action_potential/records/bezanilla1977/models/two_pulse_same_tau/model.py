# tau_c = tau_h, the paper's statement in words.


def run(inputs, settings):
    return {"tau_c": inputs["tau_h"]}


def symbolic():
    import sympy as sp
    return {"tau_c": sp.symbols("tau_h", positive=True)}
