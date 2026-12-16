# Eqn. (4), p. 505: I_K = g_K (V - V_K), inward current positive, V and V_K displacements from rest
# (depolarization negative). Solved for g_K = I_K/(V - V_K); uA/cm2 / mV = mS/cm2.


def run(inputs, settings):
    return {"gK": inputs["IK"] / (inputs["V"] - inputs["VK"])}


def symbolic():
    import sympy as sp
    IK, V, VK = sp.symbols("IK V VK", real=True)
    return {"gK": IK / (V - VK)}
