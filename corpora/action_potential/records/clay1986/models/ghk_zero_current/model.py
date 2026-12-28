# The zero of Eq. 1's numerator.
import math


def run(inputs, settings):
    return {"EK": inputs["kTq"] * math.log(inputs["Ko"] / inputs["Ki"])}


def symbolic():
    import sympy as sp
    Ko, Ki, kTq = sp.symbols("Ko Ki kTq", positive=True)
    return {"EK": kTq * sp.log(Ko / Ki)}
