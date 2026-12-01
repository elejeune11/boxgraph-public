# Slip-bond unbinding rate of a cross-linker under tension (STAR Methods, in words).
import math


def run(inputs, settings):
    return {"koff_x_star": inputs["koff_x"] * math.exp(inputs["F"] / inputs["Fb_x"])}


def symbolic():
    import sympy as sp
    koff_x, F, Fb_x = sp.symbols("koff_x F Fb_x", positive=True)
    return {"koff_x_star": koff_x * sp.exp(F / Fb_x)}
