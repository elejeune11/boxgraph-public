"""SimulatingData.m lines 8 and 247-253: T = 273.15 + temperature; erev = ((R*T)/F)*log(k_o/K_i).
Our port; R in mJ/(mol K) as the code's 8314 implies, so erev is in mV."""
import math


def run(inputs, settings):
    T = 273.15 + inputs["temperature"]
    return {"E_K": ((inputs["R"] * T) / inputs["F"]) * math.log(inputs["K_o"] / inputs["K_i"])}


def symbolic():
    import sympy as sp
    t, R, F, Ki, Ko = sp.symbols("temperature R F K_i K_o", positive=True)
    return {"E_K": (R * (sp.Rational(27315, 100) + t) / F) * sp.log(Ko / Ki)}
