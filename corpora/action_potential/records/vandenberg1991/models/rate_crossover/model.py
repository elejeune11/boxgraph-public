# Potential (mV) where y = A_y exp(+q_y x_y V/RT_F) equals z = A_z exp(-q_z x_z V/RT_F),
# with the exponent signs as printed in Table 3.
import math


def run(inputs, settings):
    s = inputs["q_y"] * inputs["x_y"] + inputs["q_z"] * inputs["x_z"]
    return {"V_cross": inputs["RT_F"] * math.log(inputs["A_z"] / inputs["A_y"]) / s}


def symbolic():
    import sympy as sp
    Ay, qy, xy, Az, qz, xz, RTF = sp.symbols("A_y q_y x_y A_z q_z x_z RT_F", positive=True)
    return {"V_cross": RTF * sp.log(Az / Ay) / (qy * xy + qz * xz)}
