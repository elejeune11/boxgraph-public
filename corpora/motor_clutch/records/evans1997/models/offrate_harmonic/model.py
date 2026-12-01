# Eq. 9 (p. 5): deep harmonic well, f_inf = 2 Eb, valid below f/f_inf ~ 1 - 1/Eb^(1/2).
# The printed integral I1(y) = int_0^y exp[-(2Eb - f)s + Eb s^2] ds with y = 1 - f/2Eb is, since
# 2Eb - f = 2 Eb y, exactly F(sqrt(Eb) y)/sqrt(Eb) with F Dawson's integral (no approximation).
import math

from scipy.special import dawsn


def run(inputs, settings):
    f, Eb = inputs["f"], inputs["Eb"]
    finf = 2 * Eb
    dE = 2 * Eb * ((f / finf) - (f / finf) ** 2 / 2)
    y = 1 - f / finf
    I1 = float(dawsn(math.sqrt(Eb) * y)) / math.sqrt(Eb)
    lb = I1 + 1 / f
    return {"nu_ratio": math.exp(dE) / lb}
