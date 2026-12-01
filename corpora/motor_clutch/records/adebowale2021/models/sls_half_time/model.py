"""Stress relaxation half time of the SLS substrate of Eq. 8 under a step strain,
for a substrate named by its category position (0 fast, 1 medium, 2 slow).

Under a held strain the SLS force relaxes as
    F(t)/F(0) = (kl + ka exp(-t/tau_s)) / (kl + ka),   tau_s = eta/ka,
so it reaches one half at t1/2 = tau_s ln(2 ka / (ka - kl)) (needs ka > kl).
Units: s and pN/nm."""
import math


def run(inputs, settings):
    k = int(round(float(inputs["cond"])))
    tau = [inputs["tau_fast"], inputs["tau_med"], inputs["tau_slow"]][k]
    ka, kl = inputs["ka"], inputs["kl"]
    if ka <= kl:
        return {"t_half": float("inf")}
    return {"t_half": tau * math.log(2 * ka / (ka - kl))}
