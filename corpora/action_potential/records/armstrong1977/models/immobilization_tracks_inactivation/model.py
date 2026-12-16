# The paper's hypothesis in words: charge immobilization is inactivation, so it has inactivation's time constant.


def run(inputs, settings):
    return {"tau_imm": inputs["tau_h"]}


def symbolic():
    import sympy as sp
    tau_h = sp.symbols("tau_h", positive=True)
    return {"tau_imm": tau_h}
