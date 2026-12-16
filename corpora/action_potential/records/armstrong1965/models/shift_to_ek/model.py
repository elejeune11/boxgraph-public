# Shift a gK(Vm) point curve to gK(Vm - EK) and resample it, by linear interpolation between the
# shifted points (linear extrapolation from the end pair by at most max_extrapolation_mV), at the
# abscissae of the curve given as `at` (only its x values are used). Abscissae farther outside
# the shifted points get no value (None).


def run(inputs, settings):
    pts = sorted(zip(inputs["g"]["x"], inputs["g"]["y"]))
    xs = [x - inputs["EK"] for x, _ in pts]
    ys = [y for _, y in pts]
    lim = settings.get("max_extrapolation_mV", 5)
    out_x, out_y = [], []
    for v in sorted(inputs["at"]["x"]):
        if v < xs[0] - lim or v > xs[-1] + lim:
            out_x.append(v)
            out_y.append(None)
            continue
        if v <= xs[0]:
            i = 0
        elif v >= xs[-1]:
            i = len(xs) - 2
        else:
            i = max(k for k in range(len(xs) - 1) if xs[k] <= v)
        y = ys[i] + (ys[i + 1] - ys[i]) * (v - xs[i]) / (xs[i + 1] - xs[i])
        out_x.append(v)
        out_y.append(y)
    return {"g_shifted": {"x": out_x, "y": out_y}}
