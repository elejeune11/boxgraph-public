# The paper's hypothesis in words: immobilized charge is freed as channels recover from inactivation.


def run(inputs, settings):
    return {"tau_Q": inputs["tau_h"]}


def symbolic():
    import sympy as sp
    tau_h = sp.symbols("tau_h", positive=True)
    return {"tau_Q": tau_h}
