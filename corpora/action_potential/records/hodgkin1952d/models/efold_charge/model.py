# Part I (p. 504): each of z singly charged particles spends a proportion exp(-E/(kT/e)) of its time
# at the inside, so the proportion of sites at which all z are at the inside varies as
# exp(-E z/(kT/e)) = exp(-E/E_e), the e-fold voltage being E_e = (kT/e) / z.


def run(inputs, settings):
    return {"Ee": inputs["kTe"] / inputs["z"]}


def symbolic():
    import sympy as sp
    kTe, z = sp.symbols("kTe z", positive=True)
    return {"Ee": kTe / z}
