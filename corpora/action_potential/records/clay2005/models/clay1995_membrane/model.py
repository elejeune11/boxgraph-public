# The revised membrane (Eqs. 2, 4-6) with n^x replaced by p_O of the Clay (1995) scheme C1 - C2 - O, as printed in the
# legend of Fig. 7 (p. 69):
#   dp_O/dt = -l23 p_1 - (l23 + l32) p_O + l23
#   dp_1/dt = -l21 - (l21 + l12) p_1 - l21 p_O          (printed; with p_2 = 1 - p_1 - p_O the scheme gives +l21)
#   dl12/dt = -1.6 (l12 - 2.2 exp(V/32))
#   l23 = 0.73 exp(V/50),  l32 = 0.092 exp(-V/25),  l21 = 0.3 exp(-V/50)
# sign_l21 is the sign of the constant term of dp_1/dt: -1 as printed, +1 in the variant clay1995_membrane_corrected.
# The equations have a steady state either way; the membrane starts in it. All else as in revised_membrane.
import importlib.util
import math
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_revised", Path(__file__).parent.parent / "revised_membrane" / "model.py")
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)


class K1995:
    """State [p1, l12, pO]."""

    def __init__(self, p, sign):
        self.p, self.sign = p, sign

    def rates(self, V):
        p = self.p
        return (p["A23"] * math.exp(V / p["S23"]), p["A32"] * math.exp(-V / p["S32"]), p["A21"] * math.exp(-V / p["S21"]))

    def steady(self, V):
        l23, l32, l21 = self.rates(V)
        l12 = self.p["A12"] * math.exp(V / self.p["S12"])
        # l23 p1 + (l23 + l32) pO = l23 ;  (l21 + l12) p1 + l21 pO = sign l21
        a, b, c, d = l23, l23 + l32, l21 + l12, l21
        det = a * d - b * c
        return [(l23 * d - b * self.sign * l21) / det, l12, (a * self.sign * l21 - c * l23) / det]

    def open(self, s):
        return s[2]

    def deriv(self, V, s):
        l23, l32, l21 = self.rates(V)
        p1, l12, po = s
        return [self.sign * l21 - (l21 + l12) * p1 - l21 * po,
                -self.p["k12"] * (l12 - self.p["A12"] * math.exp(V / self.p["S12"])),
                l23 - l23 * p1 - (l23 + l32) * po]


def simulate(inputs, settings, sign, fixed_p=False):
    m = M.Membrane(inputs, K1995(inputs, sign), M.NaHH(inputs), "ghk", True, fixed_p=fixed_p)
    return M.pulse(m, inputs, settings, True)


def run(inputs, settings):
    return simulate(inputs, settings, -1.0)
