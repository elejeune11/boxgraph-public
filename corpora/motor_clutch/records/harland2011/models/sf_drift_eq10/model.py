# Eq. 10 with Lambda as printed in Eq. 8, which carries a factor kbar.
# With Lambda in pN/(nm s) (= kPa um/s), Lambda * alpha [Pa/um] * l [um] / beta^2 [Pa^2] is 1e3 um/s.
# The printed Lambda has an extra kbar (pN/nm), so Eq. 7 is then not a velocity; kbar enters here by its
# number in pN/nm, which is what evaluating the printed formula with Table 1's numbers does.
import math

from scipy.integrate import quad


def lam(inputs):
    C = 2.0 * math.pi * inputs["R"]
    ka, kd = inputs["ka"], inputs["kd0"]
    return inputs["F"] / 2.0 * (ka + kd) / inputs["Nac"] * (kd / ka) * 3.0 * inputs["kbar"] / C


def run(inputs, settings):
    a, b, ell = inputs["alpha"], inputs["beta"], inputs["ell"]
    L = lam(inputs)

    def f(th):
        c = math.cos(th)
        return a * ell * c * c / b**2 / (1.0 - (0.5 * a * ell * c / b) ** 2)

    integral, _ = quad(f, 0.0, math.pi, epsabs=0.0, epsrel=1e-10, limit=200)
    return {"v": 1e3 * L * integral / math.pi}
