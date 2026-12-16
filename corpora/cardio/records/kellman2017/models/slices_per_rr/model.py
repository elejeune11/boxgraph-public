import math


def run(inputs, settings):
    rr_ms = 60000.0 / inputs["HR"]
    return {"n": float(math.floor((rr_ms - inputs["T_AIF"]) / inputs["T_slice"] + 1e-9))}
