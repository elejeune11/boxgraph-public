# Port of element_quality.m lines 6-22 (our code), for one element given by its three vertices.
import math


def run(inputs, settings):
    x1, y1 = inputs["x1"], inputs["y1"]
    x2, y2 = inputs["x2"], inputs["y2"]
    x3, y3 = inputs["x3"], inputs["y3"]
    l1 = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
    l2 = math.sqrt((x3 - x2) ** 2 + (y3 - y2) ** 2)
    l3 = math.sqrt((x1 - x3) ** 2 + (y1 - y3) ** 2)
    # A_e = 0.5*det([1 x1 y1; 1 x2 y2; 1 x3 y3]): signed, positive for counter-clockwise vertices
    A_e = 0.5 * ((x2 * y3 - x3 * y2) - (x1 * y3 - x3 * y1) + (x1 * y2 - x2 * y1))
    rms = math.sqrt((l1 ** 2 + l2 ** 2 + l3 ** 2) / 3.0)
    return {"Q": (4.0 / math.sqrt(3.0)) * A_e / rms ** 2}


def symbolic():
    import sympy as sp
    x1, y1, x2, y2, x3, y3 = sp.symbols("x1 y1 x2 y2 x3 y3", real=True)
    A = sp.Rational(1, 2) * sp.Matrix([[1, x1, y1], [1, x2, y2], [1, x3, y3]]).det()
    rms2 = ((x2 - x1) ** 2 + (y2 - y1) ** 2 + (x3 - x2) ** 2 + (y3 - y2) ** 2 + (x1 - x3) ** 2 + (y1 - y3) ** 2) / 3
    return {"Q": 4 / sp.sqrt(3) * A / rms2}
