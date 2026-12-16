# Eqs. 7 and 6 of Cornelissen et al. 2002 with A5-A7, for one vessel unit at shear stress tau.
# [NO] in mol/m^3; the output log10_no is log10 of [NO] in mol/m^3 (as the axes of Fig. 4 print it).
import math


def run(inputs, settings):
    da, tau = inputs["danat"], inputs["tau"]
    h = inputs["hs_hsno"]
    hs_no = inputs["hs_nomax"] * da ** h / (inputs["d50"] ** h + da ** h)  # A5
    tau50 = (inputs["O_tau50"] + inputs["S_tau50"] * da) / inputs["A"]  # A6, divided by A
    nomax = 10.0 ** (inputs["O_nomax"] + inputs["a_nomax"] * math.exp(-0.5 * ((da - inputs["x0_nomax"]) / inputs["b_nomax"]) ** 2))  # A7
    if tau <= 0:
        return {"log10_no": float("-inf"), "trf": 1.0}
    no = nomax * tau ** hs_no / (tau50 ** hs_no + tau ** hs_no)  # Eq. 7
    k = inputs["hs_trf"]
    trf = 1.0 - no ** k / (inputs["no50"] ** k + no ** k)  # Eq. 6
    return {"log10_no": math.log10(no), "trf": trf}
