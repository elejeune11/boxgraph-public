# The C-O-I scheme: the open state is left at rate gamma + kappa, so an opening lasts
# 1/(gamma + kappa) on average. A burst ends on entry to I, so the number of openings per burst
# is geometric with mean nb = (gamma + kappa)/kappa, and the nb - 1 closures to C inside it last
# 1/delta each. The mean burst duration is nb/(gamma + kappa) + (nb - 1)/delta
# = 1/kappa + gamma/(kappa delta). Rates in 1/s, durations returned in ms, one value per channel
# position present in all three input curves.


def run(inputs, settings):
    g = dict(zip(inputs["gamma"]["x"], inputs["gamma"]["y"]))
    k = dict(zip(inputs["kappa"]["x"], inputs["kappa"]["y"]))
    d = dict(zip(inputs["delta"]["x"], inputs["delta"]["y"]))
    xs = sorted(set(g) & set(k) & set(d))
    to = [1e3 / (g[x] + k[x]) for x in xs]
    tb = [1e3 * (1.0 / k[x] + g[x] / (k[x] * d[x])) for x in xs]
    return {"to": {"x": xs, "y": to}, "tb": {"x": xs, "y": tb}}
