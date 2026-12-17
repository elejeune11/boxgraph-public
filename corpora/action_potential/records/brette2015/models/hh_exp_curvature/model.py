# Local slope factor of a Na current proportional to a Boltzmann m_inf (driving force neglected,
# as in the exponential approximation the paper cites):
#   d ln m_inf / dV = (1 - m_inf)/ka  ->  slope factor = ka / (1 - m_inf(u)), u = V - V1/2 (mV).
import math


def run(inputs, settings):
    ka = inputs["ka"]
    m = 1.0 / (1.0 + math.exp(-inputs["u"] / ka))
    return {"dT": ka / (1.0 - m)}


def symbolic():
    import sympy as sp
    ka = sp.symbols("ka", positive=True)
    u = sp.symbols("u", real=True)
    m = 1 / (1 + sp.exp(-u / ka))
    return {"dT": ka / (1 - m)}
