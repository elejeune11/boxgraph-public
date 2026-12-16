# Appendix (p. 102): analytic expressions for the transient potassium (I_A) system, and the time to
# peak of g_A after a step from a large negative holding potential (p. 88):
#   g_A(v, t) = gbar_A {A_oo(v) [1 - exp(-t/tau_A)]}^3 B_0(v) exp(-t/tau_B)
# whose maximum is at t_p = tau_A ln(1 + 3 tau_B / tau_A).
# Vm in mV, times in ms. tB_factor multiplies the tau_B function (Fig. 11B multiplies it by three).
import math


def ia(V, tB_factor=1.0):
    A3 = 0.0761 * math.exp((V + 94.22) / 31.84) / (1 + math.exp((V + 1.17) / 28.93))
    tA = 0.3632 + 1.158 / (1 + math.exp((V + 55.96) / 20.12))
    B = 1 / (1 + math.exp((V + 53.3) / 14.54)) ** 4
    tB = tB_factor * (1.24 + 2.678 / (1 + math.exp((V + 50) / 16.027)))
    return {"A3_inf": A3, "A_inf": A3 ** (1 / 3), "B_inf": B, "tau_A": tA, "tau_B": tB}


def run(inputs, settings):
    r = ia(inputs["V"], inputs["tB_factor"])
    tp = r["tau_A"] * math.log(1 + 3 * r["tau_B"] / r["tau_A"])
    return {"A3_inf": r["A3_inf"], "B_inf": r["B_inf"], "tau_A": r["tau_A"], "tau_B": r["tau_B"], "t_peak": tp}
