# Eq. 2: gK = IK/(V - VK). mA/cm^2 divided by mV is mho/cm^2; x 1000 gives mmho/cm^2.


def run(inputs, settings):
    return {"gK": 1000.0 * inputs["IK"] / (inputs["V"] - inputs["VK"])}


def symbolic():
    import sympy as sp
    IK, V, VK = sp.symbols("IK V VK", real=True)
    return {"gK": 1000 * IK / (V - VK)}
