# Eq. 10 with Lambda = (F/2)((ka + kd0)/Nac)(kd0/ka)(3/C), in pN/(nm s) = kPa um/s.
# Lambda * alpha [Pa/um] * l [um] / beta^2 [Pa^2] is then 1e3 um/s. kbar is an input only for symmetry
# with the printed model; it cancels.
import math

from scipy.integrate import quad


def lam(inputs):
    C = 2.0 * math.pi * inputs["R"]
    ka, kd = inputs["ka"], inputs["kd0"]
    return inputs["F"] / 2.0 * (ka + kd) / inputs["Nac"] * (kd / ka) * 3.0 / C


def run(inputs, settings):
    a, b, ell = inputs["alpha"], inputs["beta"], inputs["ell"]
    L = lam(inputs)

    def f(th):
        c = math.cos(th)
        return a * ell * c * c / b**2 / (1.0 - (0.5 * a * ell * c / b) ** 2)

    integral, _ = quad(f, 0.0, math.pi, epsabs=0.0, epsrel=1e-10, limit=200)
    return {"v": 1e3 * L * integral / math.pi}
