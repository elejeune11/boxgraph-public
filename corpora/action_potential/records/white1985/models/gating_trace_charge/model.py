# The trapezoidal area between the points read and the trace's final level, from the first point at or after t_start.
# What moved before that point is not counted, so the charge is a lower estimate.
UA_MS_PER_CM2 = 1e-6 * 1e-3 / 1e8 / 1.602176634e-19      # 1 uA ms/cm^2 in e/um^2


def run(inputs, settings):
    p = [(t, i) for t, i in zip(inputs["I"]["x"], inputs["I"]["y"]) if settings["t_start"] - 1e-9 <= t <= settings["t_end"]]
    n = int(settings["n_final"])
    end = sum(i for _, i in p[-n:]) / n
    area = sum((b[0] - a[0]) * ((a[1] + b[1]) / 2 - end) for a, b in zip(p, p[1:]))
    return {"Q": abs(area) * UA_MS_PER_CM2}
