# Chord conductance from a point current-voltage curve: the current at Vm = RP + dV, by linear
# interpolation between the plotted points (linear extrapolation from the end pair by at most
# max_extrapolation_mV), divided by dV. mA/cm^2 per mV = S/cm^2 = 1000 mS/cm^2.


def run(inputs, settings):
    xs = list(inputs["I"]["x"])
    ys = list(inputs["I"]["y"])
    pts = sorted(zip(xs, ys))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    v = inputs["RP"] + inputs["dV"]
    lim = settings.get("max_extrapolation_mV", 5)
    if v < xs[0] - lim or v > xs[-1] + lim or len(xs) < 2:
        raise ValueError(f"Vm = {v} mV is outside the plotted points {xs[0]}..{xs[-1]} mV")
    if v <= xs[0]:
        i = 0
    elif v >= xs[-1]:
        i = len(xs) - 2
    else:
        i = max(k for k in range(len(xs) - 1) if xs[k] <= v)
    x0, x1, y0, y1 = xs[i], xs[i + 1], ys[i], ys[i + 1]
    current = y0 + (y1 - y0) * (v - x0) / (x1 - x0)
    return {"g": 1000.0 * current / inputs["dV"]}
