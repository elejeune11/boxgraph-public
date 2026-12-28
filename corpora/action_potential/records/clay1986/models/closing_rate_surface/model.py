# tau_tail^-1 = tau_0^-1 / (1 + K_o/K_D), for V < -60 mV; rates in 1/ms, concentrations in mM.


def run(inputs, settings):
    rate = inputs["rate0"] / (1 + inputs["Ko"] / inputs["KD"])
    return {"rate": rate, "tau": 1 / rate}


def symbolic():
    import sympy as sp
    rate0, KD, Ko = sp.symbols("rate0 KD Ko", positive=True)
    rate = rate0 / (1 + Ko / KD)
    return {"rate": rate, "tau": 1 / rate}
