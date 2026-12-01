# The force at which ku of Eq. 2 is smallest (lifetime largest): the catch-to-slip crossover ("critical force",
# p. 4: the lifetime of a catch bond grows with applied force until a critical value).
import math


def run(inputs, settings):
    i = inputs
    return {"f_c": math.log(i["gamma1"] * i["ku1"] / (i["gamma2"] * i["ku2"])) / (i["gamma1"] + i["gamma2"])}


def symbolic():
    import sympy as sp
    ku1, gamma1, ku2, gamma2 = sp.symbols("ku1 gamma1 ku2 gamma2", positive=True)
    return {"f_c": sp.log(gamma1 * ku1 / (gamma2 * ku2)) / (gamma1 + gamma2)}
