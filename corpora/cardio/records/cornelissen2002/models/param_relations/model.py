# Eqs. A1-A7 of Cornelissen et al. 2002 (p. 12) with Table 2, as printed. Variants set A_P50_SIGN.
import math

A_P50_SIGN = 1.0


def _ln(a, x, x0, b):
    return a * math.exp(-0.5 * (math.log(x / x0) / b) ** 2)


def relations(i, sign):
    d = i["danat"]
    h = i["hs_hsno"]
    return {
        "tmaxtop": _ln(i["aT"], d, i["x0T"], i["bT"]),  # A1
        "hs_myo": i["O_hs"] + d * i["S_hs"] + _ln(i["a_hs"], d, i["x0_hs"], i["b_hs"]),  # A2
        "p50": i["O_p50"] + d * i["S_p50"] + sign * _ln(i["a_p50"], d, i["x0_p50"], i["b_p50"]),  # A3
        "y0": _ln(i["a_y0"], 1000.0 - d, i["x0_y0"], i["b_y0"]),  # A4
        "hs_no": i["hs_nomax"] * d ** h / (i["d50"] ** h + d ** h),  # A5
        "tau50": i["O_tau50"] + i["S_tau50"] * d,  # A6
        "nomax": 10.0 ** (i["O_nomax"] + i["a_nomax"] * math.exp(-0.5 * ((d - i["x0_nomax"]) / i["b_nomax"]) ** 2)),  # A7
    }


def run(inputs, settings):
    return relations(inputs, A_P50_SIGN)
