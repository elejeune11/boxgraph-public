import math

R = 8.314462618  # J/(mol K)
F = 96485.33212  # C/mol


def _ratio(u, c):
    # (c e^u - 1)/(e^u - 1); its limit at u = 0 (the sodium potential) is unbounded unless c = 1
    if abs(u) < 1e-12:
        return float("nan")
    return (c * math.exp(u) - 1.0) / (math.exp(u) - 1.0)


def run(inputs, settings):
    rt_f_mV = 1000.0 * R * inputs["T"] / F
    xs = list(inputs["INa"]["x"])
    ys = list(inputs["INa"]["y"])
    b = [i * _ratio((v - inputs["VNa"]) / rt_f_mV, inputs["ratio"]) for v, i in zip(xs, ys)]
    return {
        "INa_low": {"x": xs, "y": b},
        "INa_low_scaled": {"x": xs, "y": [inputs["f"] * y for y in b]},
    }
