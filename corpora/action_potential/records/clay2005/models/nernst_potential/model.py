# E_K = kTq ln(Ks/Ki) (p. 65), here with the bath concentration Ko for Ks.
import math


def run(inputs, settings):
    return {"EK": inputs["kTq"] * math.log(inputs["Ko"] / inputs["Ki"])}


def symbolic():
    import sympy as sp
    k, Ko, Ki = sp.symbols("kTq Ko Ki", positive=True)
    return {"EK": k * sp.log(Ko / Ki)}
