import math


def run(inputs, settings):
    # available fraction decays as exp(-t/tau) towards zero during the pulse; t in ms
    return {"tau": -inputs["t"] / math.log(inputs["y"])}


def symbolic():
    import sympy as sp
    t, y = sp.symbols("t y", positive=True)
    return {"tau": -t / sp.log(y)}
