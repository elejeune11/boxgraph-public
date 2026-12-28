# The rate of change of the periaxonal concentration is taken as proportional to the current that carries it.


def run(inputs, settings):
    return {"tau_r": inputs["tau_acc"] * inputs["I_out"] / inputs["I_in"]}


def symbolic():
    import sympy as sp
    tau_acc, I_out, I_in = sp.symbols("tau_acc I_out I_in", positive=True)
    return {"tau_r": tau_acc * I_out / I_in}
