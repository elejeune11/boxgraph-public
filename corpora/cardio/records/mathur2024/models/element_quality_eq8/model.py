# Eq 8 as printed: Q = (4 sqrt(3)/3) * A / ||Edge_RMS||^2,
# with ||Edge_RMS|| = sqrt((a^2 + b^2 + c^2)/3). The area A of the triangle
# with edges a, b, c is taken from Heron's formula (plain geometry).
import math


def run(inputs, settings):
    a, b, c = inputs["a"], inputs["b"], inputs["c"]
    s = (a + b + c) / 2.0
    A = math.sqrt(max(s * (s - a) * (s - b) * (s - c), 0.0))
    edge_rms_sq = (a * a + b * b + c * c) / 3.0
    return {"Q": 4.0 * math.sqrt(3.0) / 3.0 * A / edge_rms_sq}


def symbolic():
    import sympy as sp
    a, b, c = sp.symbols("a b c", positive=True)
    s = (a + b + c) / 2
    A = sp.sqrt(s * (s - a) * (s - b) * (s - c))
    return {"Q": 4 * sp.sqrt(3) / 3 * A / ((a**2 + b**2 + c**2) / 3)}
