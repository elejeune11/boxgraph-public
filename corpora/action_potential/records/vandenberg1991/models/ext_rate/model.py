# k = A exp(sign q x V / (RT/F)); A in 1/s, V and RT/F in mV; sign as printed in Table 3.
import math


def run(inputs, settings):
    s = settings["sign"]
    return {"k": inputs["A"] * math.exp(s * inputs["q"] * inputs["x"] * inputs["V"] / inputs["RT_F"])}
