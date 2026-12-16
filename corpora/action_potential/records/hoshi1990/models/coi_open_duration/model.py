# In the C-O-I scheme the open state is left at rate gamma + kappa (1/s); a burst ends on
# entry to I, so the number of openings per burst is geometric with mean (gamma + kappa)/kappa.
# gamma and kappa arrive as curves over the channel position of Fig. 4B; the setting `channel`
# picks one channel.


def _at(curve, x):
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 1e-9:
            return yi
    raise ValueError(f"no value at channel {x}")


def run(inputs, settings):
    ch = float(settings["channel"])
    g, k = _at(inputs["gamma"], ch), _at(inputs["kappa"], ch)
    return {"to": 1e3 / (g + k), "nb": (g + k) / k}
