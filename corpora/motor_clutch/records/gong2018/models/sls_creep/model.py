# Standard linear solid substrate of Eq. 2 / S4 under a constant load F applied at t = 0. Units: pN, nm, s.
# At t = 0+ the dFs/dt term gives an instant step F/(ka + kl); the substrate then creeps to F/kl.
import math


def run(inputs, settings):
    F, ka, kl, eta, t = (inputs[k] for k in ("F", "ka", "kl", "eta", "t"))
    rate = ka * kl / ((ka + kl) * eta)
    return {"xs": F / kl - F * (1.0 / kl - 1.0 / (ka + kl)) * math.exp(-rate * t)}


def symbolic():
    import sympy as sp
    F, ka, kl, eta, t = sp.symbols("F ka kl eta t", positive=True)
    return {"xs": F / kl - F * (1 / kl - 1 / (ka + kl)) * sp.exp(-ka * kl * t / ((ka + kl) * eta))}
