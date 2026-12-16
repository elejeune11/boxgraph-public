# The paper's hypothesis in words: the slow OFF component is immobilized charge returning as inactivation recovers.


def run(inputs, settings):
    return {"tau_off": inputs["tau_h"]}


def symbolic():
    import sympy as sp
    tau_h = sp.symbols("tau_h", positive=True)
    return {"tau_off": tau_h}
