# Fig. 5 caption: I_K(t) = I1 [n_oo - (n_oo - n_o) exp(-(alpha_n + beta_n) t)]^4 with I1 n_oo^4 = I_o.
# Rates of the HH (1952d) K+ gate as written in this paper (p. 4, Appendix A): V in mV, rates in 1/ms.
import math


def alpha_n(V):
    x = V + 50.0
    if abs(x) < 1e-7:
        return 0.1
    return -0.01 * x / (math.exp(-0.1 * x) - 1.0)


def beta_n(V, Vo):
    return 0.125 * math.exp(-(V + 60.0) / Vo)


def run(inputs, settings):
    Vs, Vh, Vo = inputs["Vstep"], inputs["Vh"], inputs["Vo"]
    a, b = alpha_n(Vs), beta_n(Vs, Vo)
    ninf = a / (a + b)
    n0 = alpha_n(Vh) / (alpha_n(Vh) + beta_n(Vh, Vo))
    n = ninf - (ninf - n0) * math.exp(-(a + b) * inputs["t"])
    I1 = inputs["Io"] / ninf ** 4
    return {"IK": I1 * n ** 4}
