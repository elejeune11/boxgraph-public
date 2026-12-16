# Image interval and acquisition length from the time positions of a plotted trace.
import statistics


def run(inputs, settings):
    t = sorted(inputs["I"]["x"])
    dt = statistics.median(b - a for a, b in zip(t, t[1:]))
    return {"dt": dt, "T": len(t) * dt}
