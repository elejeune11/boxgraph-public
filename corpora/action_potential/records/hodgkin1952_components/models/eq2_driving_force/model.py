# Eq. 2: gK = IK/(V - VK). The paper prints the divisor (V - VK) on p. 488;
# this model gives that divisor, in mV.


def run(inputs, settings):
    return {"V_minus_VK": inputs["V"] - inputs["VK"]}


def symbolic():
    import sympy as sp
    V, VK = sp.symbols("V VK", real=True)
    return {"V_minus_VK": V - VK}
