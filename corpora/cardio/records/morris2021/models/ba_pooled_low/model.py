import statistics


# Pooled Bland-Altman statistics of the points of every given curve (x = pair mean m, y = difference d).
# Method flow = m + d/2 and experimental flow = m - d/2; R2 is the squared Pearson r between them.
def run(inputs, settings):
    k = inputs["k"]
    m, d = [], []
    for name in sorted(inputs):
        if name == "k":
            continue
        m += list(inputs[name]["x"])
        d += list(inputs[name]["y"])
    bias, sd = statistics.mean(d), statistics.stdev(d)
    a = [x + y / 2 for x, y in zip(m, d)]
    b = [x - y / 2 for x, y in zip(m, d)]
    r = statistics.correlation(a, b)
    return {"bias": bias, "sd": sd, "lower": bias - k * sd, "upper": bias + k * sd, "half": k * sd, "r2": r * r}
