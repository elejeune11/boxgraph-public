# Summary statistics of one set of per-patient points (x = age in years, y = BSA-normalized TCA
# in mm2/m2): sample mean and SD (n - 1), and the ordinary least-squares line y = a + b x.


def run(inputs, settings):
    x, y = inputs["T"]["x"], inputs["T"]["y"]
    n = len(y)
    my = sum(y) / n
    mx = sum(x) / n
    sd = (sum((v - my) ** 2 for v in y) / (n - 1)) ** 0.5
    sxx = sum((u - mx) ** 2 for u in x)
    sxy = sum((u - mx) * (v - my) for u, v in zip(x, y))
    b = sxy / sxx
    return {"mean": my, "sd": sd, "a": my - b * mx, "b": b, "n": float(n)}
