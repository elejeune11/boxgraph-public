# For each printed circle, the tail top nearest to it in time (within max_dt msec) divided by
# the driving force; a circle with no tail top that near gets no value. mA/mV = 1e3 mmho.
def run(inputs, settings):
    peaks = list(zip(inputs["peaks"]["x"], inputs["peaks"]["y"]))
    xs, ys = [], []
    for t in inputs["at"]["x"]:
        g = None
        if peaks:
            tp, ip = min(peaks, key=lambda p: abs(p[0] - t))
            if abs(tp - t) <= settings["max_dt"]:
                g = ip / inputs["D"] * 1e3
        xs.append(t)
        ys.append(g)
    return {"gNa": {"x": xs, "y": ys}}
