# An exponential that halves in t_half has the time constant t_half/ln 2.
import math


def run(inputs, settings):
    return {"tau": inputs["t_half"] / math.log(2)}


def symbolic():
    import sympy as sp
    t_half = sp.symbols("t_half", positive=True)
    return {"tau": t_half / sp.log(2)}
