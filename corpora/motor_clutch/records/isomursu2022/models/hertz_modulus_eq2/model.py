# Eq. 2: E = 3 (1 - nu^2) f / (4 R^(1/2) delta^(3/2)). f in uN, R and delta in um:
# uN / um^2 = 1e-6 N / 1e-12 m^2 = 1e6 Pa = 1e3 kPa.
import math


def run(inputs, settings):
    f, nu, R, d = inputs["f"], inputs["nu"], inputs["R"], inputs["delta"]
    return {"E": 1e3 * 3 * (1 - nu * nu) * f / (4 * math.sqrt(R) * d ** 1.5)}


def symbolic():
    import sympy as sp
    f, nu, R, d = sp.symbols("f nu R delta", positive=True)
    return {"E": 1000 * 3 * (1 - nu**2) * f / (4 * sp.sqrt(R) * d ** sp.Rational(3, 2))}
