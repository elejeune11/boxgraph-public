# Eq. 5 of Cornelissen et al. 2002 with the interpolations A2-A4 in the anatomic diameter, as printed.
# Variants set A_P50_SIGN.
import math

A_P50_SIGN = 1.0


def _ln(a, x, x0, b):
    return a * math.exp(-0.5 * (math.log(x / x0) / b) ** 2)


def tone(inputs, sign):
    da, P = inputs["danat"], inputs["P"]
    hs = inputs["O_hs"] + da * inputs["S_hs"] + _ln(inputs["a_hs"], da, inputs["x0_hs"], inputs["b_hs"])  # A2
    p50 = inputs["O_p50"] + da * inputs["S_p50"] + sign * _ln(inputs["a_p50"], da, inputs["x0_p50"], inputs["b_p50"])  # A3
    y0 = _ln(inputs["a_y0"], 1000.0 - da, inputs["x0_y0"], inputs["b_y0"])  # A4
    if P <= 0:
        return {"tone": y0}
    return {"tone": y0 + P ** hs / (p50 ** hs + P ** hs)}  # Eq. 5


def run(inputs, settings):
    return tone(inputs, A_P50_SIGN)
